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


from collections.abc import Callable
from pathlib import Path

import pygame as pg

from james._internals.img_cache import img_cache
from james.ctx import RenderContext
from james.helpers.base_elem import Element
from james.helpers.custom_types import SupportsGetItemColour
from james.helpers.enums import TextAlign
from james.helpers.utils import (
    draw_multiline_text,
    get_multiline_text_size,
    get_text_surf,
    resize_to_fit,
)


class Button[K](Element[K]):
    """Abstract button class with click behaviour and an optional `on_click` callback."""

    def __init__(
            self, *, flex: float = 0, shrink: float = 0.0,
            text: str = "", font: pg.font.Font | None = None, inset: int = 0,
            fixed_size: tuple[int, int] | None = None, img_path: Path | None = None,
            img_inset: int = 0,
            k_bg_colour: K | None = None,
            k_bg_hovered: K | None = None,
            k_bg_pressed: K | None = None,
            k_fg_colour: K,
            k_fg_hovered: K | None = None,
            k_fg_pressed: K | None = None,
            k_border_colour: K | None = None,
            k_border_hovered: K | None = None,
            k_border_pressed: K | None = None,
            border_w: int = 0,
            hover_tooltip: Element | None = None,
            on_click: Callable[[], None] | None = None
        ) -> None:
        super().__init__(flex=flex, shrink=shrink, hover_tooltip=hover_tooltip, interactive=True)

        self.text = text
        self.font = font
        self.inset = inset
        self.fixed_size = fixed_size
        self.img_path = img_path
        self.img_inset = img_inset

        self.k_bg_colour = k_bg_colour
        self.k_bg_hovered = k_bg_hovered if k_bg_hovered is not None else k_bg_colour
        self.k_bg_pressed = k_bg_pressed if k_bg_pressed is not None else k_bg_colour

        self.k_fg_colour = k_fg_colour
        self.k_fg_hovered = k_fg_hovered if k_fg_hovered is not None else k_fg_colour
        self.k_fg_pressed = k_fg_pressed if k_fg_pressed is not None else k_fg_colour

        self.k_border_colour = k_border_colour
        self.k_border_hovered = k_border_hovered if k_border_hovered is not None else k_border_colour
        self.k_border_pressed = k_border_pressed if k_border_pressed is not None else k_border_colour

        self.border_w = border_w
        self.on_click = on_click

        # A click activates only after the primary button is pressed and released.
        self._armed = False

    def handle_event(self, event: pg.Event) -> bool:
        if not self.visible or self.disabled:
            self._armed = False
            return False

        if event.type == pg.MOUSEBUTTONDOWN:
            if event.button != 1 or not self._event_hits_self(event):
                return False
            self._armed = True
            return True

        if event.type != pg.MOUSEBUTTONUP or event.button != 1:
            return False

        was_armed = self._armed
        self._armed = False

        if not was_armed:
            return False

        if self._event_hits_self(event) and self._should_activate() and self.on_click is not None:
            self.on_click()

        return True

    def _should_activate(self) -> bool:
        """Base method for whether a button should activate.
        Override this to make a Button only activate conditionally when clicked."""

        return True

    def _event_hits_self(self, event: pg.Event) -> bool:
        # XXX: This may need further testing as it doesn't look like it checks
        # for whether the click may be not overlapping with its parent.

        pos = event.pos if hasattr(event, "pos") else pg.mouse.get_pos()
        if self.parent is not None:
            # contains_point expects coordinates in the button parent's space.
            pos = self.parent.global_to_local(pos)
        return self.contains_point(pos)

    def _get_text_size_with_inset(self) -> tuple[int, int]:
        """Get text size, including inset."""
        if not self.font:
            return (0, 0)

        text_size = self.font.size(self.text)
        return text_size[0] + 2 * self.inset, text_size[1] + 2 * self.inset

    @property
    def k_bg(self) -> K | None:
        return (
            self.k_bg_pressed if self.pressed or self._armed
            else self.k_bg_hovered if self.hovered
            else self.k_bg_colour
        )

    @property
    def k_fg(self) -> K | None:
        return (
            self.k_fg_pressed if self.pressed or self._armed
            else self.k_fg_hovered if self.hovered
            else self.k_fg_colour
        )

    @property
    def k_border(self) -> K | None:
        return (
            self.k_border_pressed if self.pressed or self._armed
            else self.k_border_hovered if self.hovered
            else self.k_border_colour
        )


class RectButton[K](Button):
    def __init__(
            self, *, flex: float = 0, shrink: float = 0.0,
            text: str = "", font: pg.font.Font | None = None, inset: int = 0,
            fixed_size: tuple[int, int] | None = None, img_path: Path | None = None,
            img_inset: int = 0,
            k_bg_colour: K | None = None,
            k_bg_hovered: K | None = None,
            k_bg_pressed: K | None = None,
            k_fg_colour: K,
            k_fg_hovered: K | None = None,
            k_fg_pressed: K | None = None,
            k_border_colour: K | None = None,
            k_border_hovered: K | None = None,
            k_border_pressed: K | None = None,
            border_w: int = 0,
            hover_tooltip: Element | None = None,
            on_click: Callable[[], None] | None = None,
            text_align: TextAlign = TextAlign.LEFT,
            line_spacing: float = 1.0
        ) -> None:
        super().__init__(
            flex=flex, shrink=shrink, text=text, font=font, inset=inset,
            fixed_size=fixed_size, img_path=img_path, img_inset=img_inset,
            k_bg_colour=k_bg_colour, k_bg_hovered=k_bg_hovered, k_bg_pressed=k_bg_pressed,
            k_fg_colour=k_fg_colour, k_fg_hovered=k_fg_hovered, k_fg_pressed=k_fg_pressed,
            k_border_colour=k_border_colour, k_border_hovered=k_border_hovered,
            k_border_pressed=k_border_pressed, border_w=border_w, hover_tooltip=hover_tooltip,
            on_click=on_click,
        )
        self.text_align = text_align
        self.line_spacing = line_spacing

    def preferred_size(self) -> tuple[int, int]:
        if self.fixed_size is not None:
            return self.fixed_size
        if self.font is None:
            return (0, 0)
        return get_multiline_text_size(self.text, self.font, self.inset, self.line_spacing)

    def layout(self, rect: pg.Rect) -> None:
        self.assign_rect(rect)

    def draw_primitive(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        """Draws a primitive, borderless rectangular button."""

        # Draw the button's background
        if self.k_bg is not None:
            pg.draw.rect(surface, theme[self.k_bg], self.rect)

        # Draw icon
        if self.img_path is not None and self.k_fg is not None:
            img_w = max(0, self.rect.width - 2 * self.img_inset)
            img_h = max(0, self.rect.height - 2 * self.img_inset)
            img_dims = resize_to_fit((img_cache.get_base_cache(self.img_path).get_size()), (img_w, img_h))
            img_surf = img_cache.get_tinted_scaled_img(self.img_path, theme[self.k_fg], (int(img_dims[0]), int(img_dims[1])))
            surface.blit(img_surf, img_surf.get_rect(center=self.rect.center))

        # Draw text
        if self.k_fg is not None and self.font is not None:
            draw_multiline_text(
                surface, self.text, self.font, theme[self.k_fg], self.rect,
                self.inset, self.text_align, self.line_spacing,
            )

    def draw_default_border(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        """Draws a default border style using `self.border_w` and `self.k_border_colour` if set."""
        if self.k_border is not None and self.border_w:
            pg.draw.rect(surface, theme[self.k_border], self.rect, self.border_w)

    def draw(self, render_ctx: RenderContext) -> None:
        if not self.visible or not render_ctx.clip_rect.colliderect(self.rect):
            return

        self.draw_primitive(render_ctx.out_surface, render_ctx.theme)
        self.draw_default_border(render_ctx.out_surface, render_ctx.theme)


class CircleButton[K](Button):
    def __init__(
            self, *, r: int, flex: float = 0, shrink: float = 0.0,
            text: str = "", font: pg.font.Font | None = None, inset: int = 0,
            fixed_size: tuple[int, int] | None = None, img_path: Path | None = None,
            img_inset: int = 0,
            k_bg_colour: K | None = None,
            k_bg_hovered: K | None = None,
            k_bg_pressed: K | None = None,
            k_fg_colour: K,
            k_fg_hovered: K | None = None,
            k_fg_pressed: K | None = None,
            k_border_colour: K | None = None,
            k_border_hovered: K | None = None,
            k_border_pressed: K | None = None,
            border_w: int = 0,
            hover_tooltip: Element | None = None,
            on_click: Callable[[], None] | None = None
        ) -> None:
        super().__init__(
            flex=flex, shrink=shrink, text=text, font=font, inset=inset,
            fixed_size=fixed_size, img_path=img_path, img_inset=img_inset,
            k_bg_colour=k_bg_colour, k_bg_hovered=k_bg_hovered, k_bg_pressed=k_bg_pressed,
            k_fg_colour=k_fg_colour, k_fg_hovered=k_fg_hovered, k_fg_pressed=k_fg_pressed,
            k_border_colour=k_border_colour, k_border_hovered=k_border_hovered,
            k_border_pressed=k_border_pressed, border_w=border_w, hover_tooltip=hover_tooltip,
            on_click=on_click,
        )
        self.r = r

    def contains_point(self, pos: tuple[int, int]) -> bool:
        dx = pos[0] - self.rect.centerx
        dy = pos[1] - self.rect.centery
        return (dx * dx) + (dy * dy) <= (self.r * self.r)

    def draw_primitive(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        """Draws a primitive, borderless circular button."""

        # Draw background
        if self.k_bg is not None:
            pg.draw.circle(surface, theme[self.k_bg], self.rect.center, self.r)

        # Draw icon, but bound to the button circle
        if self.img_path is not None and self.k_fg is not None:
            img_w = max(0, self.rect.width - 2 * self.img_inset)
            img_h = max(0, self.rect.height - 2 * self.img_inset)
            img_surf = img_cache.get_tinted_scaled_img(
                self.img_path, theme[self.k_fg], (img_w, img_h),
                constrain_proportions=True
            )
            surface.blit(img_surf, img_surf.get_rect(center=self.rect.center))

        # Draw the text
        if self.text and self.k_fg is not None and self.font is not None:
            text_surf = get_text_surf(self.font, self.text, theme[self.k_fg])
            surface.blit(text_surf, text_surf.get_rect(center=self.rect.center))

    def draw_default_border(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        """Draws a default circular button border."""
        if self.k_border is not None and self.border_w:
            pg.draw.circle(surface, theme[self.k_border], self.rect.center, self.r, width=self.border_w)

    def draw(self, render_ctx: RenderContext) -> None:
        if not self.visible or not render_ctx.clip_rect.colliderect(self.rect):
            return

        self.draw_primitive(render_ctx.out_surface, render_ctx.theme)
        self.draw_default_border(render_ctx.out_surface, render_ctx.theme)

    def preferred_size(self) -> tuple[int, int]:
        return (2 * self.r, 2 * self.r)

    def layout(self, rect: pg.Rect) -> None:
        self.assign_rect(rect)
