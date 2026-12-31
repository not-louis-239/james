# Copyright 2026 Louis Masarei-Boulton

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at

#     http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


from typing import Final

import pygame as pg

from james._internals.constants import DUMMY_SURFACE
from james.ctx import RenderContext
from james.helpers.base_elem import Element
from james.helpers.custom_types import SupportsGetItemColour
from james.helpers.enums import HAlign, VAlign
from james.helpers.scroll_physics import ScrollPhysics
from james.helpers.utils import clamp, contains_element


class ScrollableDisplay[K](Element[K]):
    """Creates a display that is vertically scrollable.
    Its height depends on the preferred size of the contents inside of the display."""
    def __init__(
            self, child: Element, *,
            flex: float = 0.0,
            shrink: float = 1.0,
            k_bg: K | None = None,
            k_border: K | None = None,
            border_w: int = 0,
            hover_tooltip: Element | None = None,
            min_internal_w: int = 0,
            min_internal_h: int = 0,
            fill_width: bool = False,
            fill_height: bool = False,
            fade_w: int = 0,
            fade_h: int = 0,
            auto_refresh: bool = True,
            use_work_surface: bool = False,
        ) -> None:
        """
        Notes:

        fill_width (bool):
            Forces the child's minimum width to the same width as the `ScrollableDisplay`'s viewport.
        fill_height (bool):
            Forces the child's minimum height to the same height as the `ScrollableDisplay`'s viewport.

        When auto-refresh is suppressed, the ScrollableDisplay won't refresh its internal surface
        every frame. You can still force-refresh by calling `refresh_internal_surface` manually.

        This can improve performance if no objects in the ScrollableDisplay are expected to change
        appearance over time on their own (such as if you're displaying a text log), but if such
        objects exist, their visual state will not be reflected until you force-refresh.

        use_work_surface (bool):
            When false, draws the child directly to the output surface through a subsurface.
            This may improve performance but may cause artefacts for components with alpha.

            Additional changes when `use_work_surface` is disabled:
              - Fade is not supported.
              - `auto_refresh` is irrelevant.
        """

        super().__init__(flex=flex, shrink=shrink, interactive=True, hover_tooltip=hover_tooltip)

        self.child = child
        self.children = [child]
        if child is not None:
            child.parent = self

        # Surface to render the content to.
        self.internal_surface = DUMMY_SURFACE
        # Surface to render the fade mask to.
        self.fade_mask = DUMMY_SURFACE
        # Surface to render the content to, with the fade mask applied.
        self.fade_work_surface = DUMMY_SURFACE

        self.physics = ScrollPhysics(disp_topleft=(0, 0), disp_botright=(0, 0))

        self.k_bg = k_bg
        self.k_border = k_border
        self.border_w = border_w

        self.min_internal_w = min_internal_w
        self.min_internal_h = min_internal_h
        self.fill_width = fill_width
        self.fill_height = fill_height
        self.auto_refresh = auto_refresh
        self.use_work_surface = use_work_surface

        if fade_w < 0:
            raise ValueError("fade_w must be non-negative")
        self.fade_w: Final = fade_w

        if fade_h < 0:
            raise ValueError("fade_h must be non-negative")
        self.fade_h: Final = fade_h

    def jump_to(
        self,
        element: Element,
        halign: HAlign | None = None,
        valign: VAlign | None = None,
        # TODO: add an optional `animation_time_s` to jump with animation
    ) -> None:
        """Jump the ScrollableDisplay so that a specific element aligns with the specified anchors,
        resetting velocity upon jumping."""

        # Validate containment
        if not contains_element(self, element):
            raise ValueError(
                f"Cannot jump to an element not in this ScrollableDisplay: "
                f"'{type(element).__name__}'"
            )

        if element is self:
            raise ValueError("Cannot jump a ScrollableDisplay to itself")

        halign = halign or HAlign.LEFT
        valign = valign or VAlign.TOP

        rect = element.rect
        viewport = self.rect

        # Calculate horizontal displacement
        match halign:
            case HAlign.LEFT:
                x = rect.left
            case HAlign.CENTRE:
                x = rect.centerx - viewport.width / 2
            case HAlign.RIGHT:
                x = rect.right - viewport.width

        # Calculate vertical displacement
        match valign:
            case VAlign.TOP:
                y = rect.top
            case VAlign.CENTRE:
                y = rect.centery - viewport.height / 2
            case VAlign.BOTTOM:
                y = rect.bottom - viewport.height

        self.physics.disp.update(x, y)
        self.physics.disp.x = clamp(self.physics.disp.x, self.physics.disp_topleft.x, self.physics.disp_botright.x)
        self.physics.disp.y = clamp(self.physics.disp.y, self.physics.disp_topleft.y, self.physics.disp_botright.y)
        self.physics.vel.update(0)

    def _calc_internal_size(self) -> tuple[int, int]:
        child_preferred_w, child_preferred_h = self.child.preferred_size()
        viewport_w, viewport_h = self.rect.size

        content_w = max(
            child_preferred_w,
            self.min_internal_w,
            viewport_w if self.fill_width else 0,
        )

        content_h = max(
            child_preferred_h,
            self.min_internal_h,
            viewport_h if self.fill_height else 0,
        )

        return (content_w, content_h)

    def _refresh_surface_sizes_and_masks(self) -> None:
        """Resize `self`'s working surfaces as required.
        Refresh the mask as necessary."""

        required_size = self._calc_internal_size()

        if self.internal_surface is DUMMY_SURFACE or required_size != self.internal_surface.get_size():
            self.internal_surface = pg.Surface(required_size, pg.SRCALPHA)

        viewport_size = self.rect.size
        if self.fade_mask is DUMMY_SURFACE or viewport_size != self.fade_mask.get_size():
            self.fade_mask = pg.Surface(viewport_size, pg.SRCALPHA)
            self._refresh_mask()

        if self.fade_work_surface is DUMMY_SURFACE or viewport_size != self.fade_work_surface.get_size():
            self.fade_work_surface = pg.Surface(viewport_size, pg.SRCALPHA)

    def _opacity(self, distance: int, fade: int) -> float:
        """Calculate the opacity of a single pixel using smoothstep."""
        if not fade:
            return 1.0
        t = min(1.0, distance / fade)
        return t * t * (3.0 - 2.0 * t)

    def _refresh_mask(self) -> None:
        """Build a viewport-sized white mask with smooth alpha fades at its edges."""
        self.fade_mask.fill((255, 255, 255, 255))

        width, height = self.fade_mask.get_size()

        x_count = min(self.fade_w, (width + 1) // 2)
        y_count = min(self.fade_h, (height + 1) // 2)

        x_alpha = [self._opacity(x, self.fade_w) for x in range(x_count)]
        y_alpha = [self._opacity(y, self.fade_h) for y in range(y_count)]

        # Horizontal edge fades.
        for x, ax in enumerate(x_alpha):
            alpha = round(255 * ax)
            colour = (255, 255, 255, alpha)

            self.fade_mask.fill(colour, (x, y_count, 1, height - 2 * y_count))
            self.fade_mask.fill(colour, (width - 1 - x, y_count, 1, height - 2 * y_count))

        # Vertical edge fades.
        for y, ay in enumerate(y_alpha):
            alpha = round(255 * ay)
            colour = (255, 255, 255, alpha)

            self.fade_mask.fill(colour, (x_count, y, width - 2 * x_count, 1))
            self.fade_mask.fill(colour, (x_count, height - 1 - y, width - 2 * x_count, 1))

        # Corner fades, combining horizontal and vertical opacity.
        for y, ay in enumerate(y_alpha):
            for x, ax in enumerate(x_alpha):
                alpha = round(255 * ax * ay)
                colour = (255, 255, 255, alpha)

                self.fade_mask.set_at((x, y), colour)
                self.fade_mask.set_at((width - 1 - x, y), colour)
                self.fade_mask.set_at((x, height - 1 - y), colour)
                self.fade_mask.set_at((width - 1 - x, height - 1 - y), colour)

    def refresh_internal_surface(self, theme: SupportsGetItemColour) -> None:
        """Redraws `self`'s internal surface. Could be expensive depending
        on what is inside `self`. """

        # Resize the surfaces if needed
        self._refresh_surface_sizes_and_masks()

        # Then redraw the content
        clip_rect = self._get_displayable_rect()
        self.internal_surface.fill((0, 0, 0, 0), clip_rect)

        redraw_ctx = RenderContext(
            out_surface=self.internal_surface,
            theme=theme,
            clip_rect=clip_rect
        )

        self.child.draw(redraw_ctx)

    def to_local(self, pos: tuple[int, int]) -> tuple[int, int]:
        dx, dy = pos[0] - self.rect.x, pos[1] - self.rect.y
        s_x, s_y = self.physics.disp
        return int(dx + s_x), int(dy + s_y)

    def _get_displayable_rect(self) -> pg.Rect:
        return pg.Rect(
            self.physics.disp.x,
            self.physics.disp.y,
            self.rect.width,
            self.rect.height
        )

    def blit_relevant_surf(self, dest_surface: pg.Surface) -> None:
        """Blits the relevant portion of `self.internal_surface` to `dest_surface`,
        accounting for fade."""

        displayable_rect = self._get_displayable_rect()

        if not self.fade_w and not self.fade_h:
            dest_surface.blit(
                self.internal_surface, (
                    self.rect.x,
                    self.rect.y
                ), area=displayable_rect
            )
            return

        self.fade_work_surface.fill((0, 0, 0, 0))

        self.fade_work_surface.blit(
            self.internal_surface,
            (0, 0),
            area=displayable_rect,
        )

        self.fade_work_surface.blit(
            self.fade_mask,
            (0, 0),
            special_flags=pg.BLEND_RGBA_MULT,
        )

        dest_surface.blit(self.fade_work_surface, self.rect.topleft)

    def update(self, dt_s: float) -> None:
        self.update_physics_bounds()
        self.physics.update(dt_s=dt_s)

    def handle_event(self, event: pg.Event) -> bool:
        if self.disabled:
            return False

        if event.type != pg.MOUSEWHEEL:
            return False

        pos = event.pos if hasattr(event, "pos") else pg.mouse.get_pos()
        root: Element = self
        while root.parent is not None:
            root = root.parent

        hit = root.hit_test(pos)
        if hit is None or (hit is not self and self not in hit.parents):
            return False

        # Only the innermost scroll display under the pointer consumes the wheel.
        current = hit
        while current is not self:
            if isinstance(current, ScrollableDisplay):
                return False
            if current.parent is None:
                return False
            current = current.parent

        self.physics.handle_scroll(event)
        return True

    def draw_primitive(self, render_ctx: RenderContext) -> None:
        """Draw the content of `self` to the given surface (borderless)."""

        if not self.use_work_surface:
            if self.k_bg is not None:
                pg.draw.rect(render_ctx.out_surface, render_ctx.theme[self.k_bg], self.rect)

            viewport = self.rect.clip(render_ctx.clip_rect).clip(render_ctx.out_surface.get_rect())
            if viewport.width > 0 and viewport.height > 0:
                output_view = render_ctx.out_surface.subsurface(viewport)
                offset = (
                    self.rect.x - self.physics.disp.x - viewport.x,
                    self.rect.y - self.physics.disp.y - viewport.y,
                )

                # Element drawing uses absolute rects. Temporarily translate the
                # subtree into the subsurface's coordinate space and restore it after.
                translated: list[tuple[Element, pg.Rect]] = []
                stack = [self.child]
                while stack:
                    element = stack.pop()
                    translated.append((element, element.rect.copy()))
                    element.rect.move_ip(offset)
                    stack.extend(element.children)
                try:
                    self.child.draw(RenderContext(
                        out_surface=output_view,
                        theme=render_ctx.theme,
                        clip_rect=output_view.get_rect(),
                    ))
                finally:
                    for element, rect in translated:
                        element.rect = rect
            return

        if self.auto_refresh and self.use_work_surface:
            self.refresh_internal_surface(render_ctx.theme)

        # Background
        if self.k_bg is not None:
            pg.draw.rect(render_ctx.out_surface, render_ctx.theme[self.k_bg], self.rect)

        # Get the relevant part of `self`'s internal surface
        # and draw it on the given surface.
        self.blit_relevant_surf(render_ctx.out_surface)

    def draw_default_border(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        # Draw border
        if self.border_w and self.k_border is not None:
            pg.draw.rect(surface, theme[self.k_border], self.rect, width=self.border_w)

    def preferred_size(self) -> tuple[int, int]:
        # A ScrollableDisplay takes on the preferred size of its child
        # so that it doesn't have to scroll if it doesn't need to.
        return self.child.preferred_size()

    def scroll_to_top(self) -> None:
        self.physics.disp[1] = self.physics.disp_topleft[1]

    def scroll_to_bottom(self) -> None:
        self.physics.disp[1] = self.physics.disp_botright[1]

    def update_physics_bounds(self) -> None:
        """Update internal physics bounds without affecting `self`."""

        child_max_x, child_max_y = self.child.preferred_size()
        self.physics.disp_botright.x = max(0, child_max_x - self.rect.width)
        self.physics.disp_botright.y = max(0, child_max_y - self.rect.height)

    def layout(self, rect: pg.Rect) -> None:
        # Layout oneself to the rect to which it has been assigned (from a parent)
        # Then calculate the size of `self`'s internal rect and layout children according to it.
        self.assign_rect(rect)

        # Enforce minimum size constraints so that the child doesn't collapse in on themself.
        child_size = self._calc_internal_size()

        # Layout
        self.child.layout(pg.Rect(0, 0, *child_size))

    def draw(self, render_ctx: RenderContext) -> None:
        if not self.visible or not render_ctx.clip_rect.colliderect(self.rect):
            return

        self.draw_primitive(render_ctx)
        self.draw_default_border(render_ctx.out_surface, render_ctx.theme)
