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


import pygame as pg
from pygame import Rect

from james.ctx import RenderContext
from james.elements.containers.scrollable_display import ScrollableDisplay
from james.helpers.base_elem import Element


class Scrollbar[K](Element[K]):
    """A vertical scrollbar."""

    def __init__(
            self, *, flex: float = 0, shrink: float = 0,
            interactive: bool = True, hover_tooltip: Element | None = None,
            tied_to: ScrollableDisplay,
            bar_thickness: int, groove_thickness: int,
            k_bar: K,
            k_bar_hovered: K | None = None,
            k_bar_pressed: K | None = None,
            k_groove: K
        ) -> None:
        super().__init__(flex=flex, shrink=shrink, interactive=interactive, hover_tooltip=hover_tooltip)
        self.tied_to = tied_to
        self.bar_thickness = bar_thickness
        self.groove_thickness = groove_thickness
        self.k_bar = k_bar
        self.k_bar_hovered = k_bar_hovered if k_bar_hovered is not None else k_bar
        self.k_bar_pressed = k_bar_pressed if k_bar_pressed is not None else k_bar
        self.k_groove = k_groove

        # Preserve the pointer's offset from the thumb top while dragging.
        self._drag_offset_y: int | None = None

    def handle_event(self, event: pg.Event) -> bool:
        if not self.visible or self.disabled:
            self._drag_offset_y = None
            return False

        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos if hasattr(event, "pos") else pg.mouse.get_pos()
            if self.parent is not None:
                pos = self.parent.global_to_local(pos)

            viewport_height = self.rect.height
            bar_height = int(self._get_bar_height_ratio() * viewport_height)
            scroll_range = self.tied_to.physics.disp_botright.y

            if scroll_range <= 0 or bar_height >= viewport_height:
                return False

            frac = self.tied_to.physics.disp.y / scroll_range
            bar_top = self.rect.y + (viewport_height - bar_height) * frac

            thumb_rect = pg.Rect(
                self.rect.x,
                bar_top,
                self.bar_thickness,
                bar_height,
            )

            if thumb_rect.collidepoint(pos):
                # Preserve the pointer's offset within the thumb.
                self._drag_offset_y = pos[1] - thumb_rect.y
            else:
                # Centre the thumb on the click position.
                self._drag_offset_y = bar_height // 2

            assert self._drag_offset_y is not None

            # Immediately update the scroll position.
            travel = viewport_height - bar_height
            frac = min(
                1.0,
                max(
                    0.0,
                    (pos[1] - self.rect.y - self._drag_offset_y) / travel,
                ),
            )

            self.tied_to.physics.disp.y = scroll_range * frac
            self.tied_to.physics.vel.y = 0

            return True

        elif event.type == pg.MOUSEMOTION and self._drag_offset_y is not None:
            pos = event.pos if hasattr(event, "pos") else pg.mouse.get_pos()
            if self.parent is not None:
                pos = self.parent.global_to_local(pos)

            viewport_height = self.rect.height
            bar_height = int(self._get_bar_height_ratio() * viewport_height)
            travel = viewport_height - bar_height

            if travel <= 0:
                self._drag_offset_y = None
                return False

            frac = min(
                1.0,
                max(
                    0.0,
                    (pos[1] - self.rect.y - self._drag_offset_y) / travel,
                ),
            )

            self.tied_to.physics.disp.y = (
                self.tied_to.physics.disp_botright.y * frac
            )
            self.tied_to.physics.vel.y = 0

            return True

        elif (
            event.type == pg.MOUSEBUTTONUP
            and event.button == 1
            and self._drag_offset_y is not None
        ):
            self._drag_offset_y = None
            return True

        return False

    def _get_bar_height_ratio(self) -> float:
        """Calculate and return the scrollbar thumb height as a
        ratio of the total available groove height.
        Returns a value in [0..1]"""

        display = self.tied_to

        viewport_height = display.rect.height
        content_height = display.internal_surface.get_height()

        if content_height <= viewport_height:
            return 1.0
        return display.rect.height / content_height

    def preferred_size(self) -> tuple[int, int]:
        # Zero intrinsic height - it takes the height of whatever
        # space is left in its parent container.
        return (max(self.bar_thickness, self.groove_thickness), 0)

    def layout(self, rect: Rect) -> None:
        self.assign_rect(rect)

    def draw_default(self, render_ctx: RenderContext) -> None:
        if not self.visible or not render_ctx.clip_rect.colliderect(self.rect):
            return

        centre_x = self.rect.x + self.rect.w // 2

        # Draw the groove first
        groove_left_x = centre_x - self.groove_thickness // 2
        pg.draw.rect(render_ctx.out_surface, render_ctx.theme[self.k_groove], (groove_left_x, self.rect.y, self.groove_thickness, self.rect.h))

        # Draw the scroll bar
        if self.pressed or self._drag_offset_y is not None:
            k_bar = self.k_bar_pressed
        elif self.hovered:
            k_bar = self.k_bar_hovered
        else:
            k_bar = self.k_bar

        # This assumes that the left will always allow the exact
        # amount of space for the bar to be centred in `self`'s rect.
        bar_left_x = self.rect.centerx - self.bar_thickness / 2
        bar_height = self._get_bar_height_ratio() * self.rect.h

        # How far down the bar is as a fraction in [0..1] of how far down it can go
        if self.tied_to.physics.disp_botright.y == 0:
            frac = 0
        else:
            frac = (self.tied_to.physics.disp.y / self.tied_to.physics.disp_botright.y)

        # Draw the scroll thumb itself
        bar_top_y = self.rect.y + (self.rect.h - bar_height) * frac
        pg.draw.rect(render_ctx.out_surface, render_ctx.theme[k_bar], (bar_left_x, bar_top_y, self.bar_thickness, bar_height))
