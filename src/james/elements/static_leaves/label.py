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


from __future__ import annotations

from typing import Final

import pygame as pg

from james.ctx import RenderContext
from james.helpers.base_elem import Element
from james.helpers.custom_types import SupportsGetItemColour
from james.helpers.enums import TextAlign
from james.helpers.utils import draw_multiline_text, get_multiline_text_size


class Label[K](Element[K]):
    def __init__(
            self, *, flex: float = 0, shrink: float = 0.0,
            text: str = "", font: pg.font.Font, inset: int = 0,
            text_align: TextAlign = TextAlign.LEFT,
            line_spacing: float = 1.0,
            k_fg: K, k_bg: K | None = None, k_border: K | None = None,
            border_w: int = 0,
            hover_tooltip: Element | None = None
        ) -> None:
        super().__init__(flex=flex, shrink=shrink, hover_tooltip=hover_tooltip, interactive=True)

        self._cached_preferred_size: tuple[int, int] | None = None
        self._cached_line_height: float | None = None

        self._text = text
        self.font: Final = font
        self.inset: Final = inset
        self.text_align: Final = text_align
        self.line_spacing: Final = line_spacing

        self.k_fg = k_fg
        self.k_bg = k_bg
        self.k_border = k_border
        self.border_w = border_w

    def set_text(self, text: str) -> None:
        old_text = self._text
        self._text = text

        if self._text != old_text:
            self._cached_preferred_size = None
            self.invalidate_layout()

    def _calculate_line_height(self) -> float:
        if self._cached_line_height is None:
            self._cached_line_height = self.font.get_height() * self.line_spacing

        return self._cached_line_height

    def _calculate_preferred_size(self) -> tuple[int, int]:
        return get_multiline_text_size(self._text, self.font, self.inset, self.line_spacing)

    def preferred_size(self) -> tuple[int, int]:
        if self._cached_preferred_size is None:
            self._cached_preferred_size = self._calculate_preferred_size()

        return self._cached_preferred_size

    def draw_primitive(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        """Draws a label to a surface. If a `self.k_bg` is set and not None,
        draws a solid background."""

        # Background
        if self.k_bg is not None:
            pg.draw.rect(surface, theme[self.k_bg], self.rect)

        # Text
        draw_multiline_text(
            surface, self._text, self.font, theme[self.k_fg], self.rect,
            self.inset, self.text_align, self.line_spacing,
        )

    def draw_default_border(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        if self.border_w and self.k_border is not None:
            pg.draw.rect(surface, theme[self.k_border], self.rect, width=self.border_w)

    def layout(self, rect: pg.Rect) -> None:
        self.assign_rect(rect)

    def draw(self, render_ctx: RenderContext) -> None:
        if not self.visible or not render_ctx.clip_rect.colliderect(self.rect):
            return

        self.draw_primitive(render_ctx.out_surface, render_ctx.theme)
        self.draw_default_border(render_ctx.out_surface, render_ctx.theme)
