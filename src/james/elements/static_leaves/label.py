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

from enum import Enum, auto
from math import ceil
from typing import Final

import pygame as pg

from james.helpers.base_elem import Element
from james.helpers.custom_types import SupportsGetItemColour
from james.helpers.utils import crop_text_to_fit, get_text_surf


class TextAlign(Enum):
    LEFT = auto()
    CENTRE = auto()
    RIGHT = auto()
    JUSTIFY = auto()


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
        lines = self._text.split("\n")
        text_w = max(self.font.size(line)[0] for line in lines)
        text_h = ceil(
            self.font.get_height() + (len(lines) - 1) * self._calculate_line_height()
        )
        return (text_w + 2 * self.inset, text_h + 2 * self.inset)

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
        lines = self._text.split("\n")
        content_width = max(0, self.rect.width - 2 * self.inset)
        line_height = self._calculate_line_height()
        x_left = self.rect.x + self.inset
        y_top = self.rect.y + self.inset

        for index, line in enumerate(lines):
            cropped_line = crop_text_to_fit(line, self.font, content_width)
            if not cropped_line:
                continue

            if (
                self.text_align is TextAlign.JUSTIFY
                and index < len(lines) - 1
                and cropped_line == line
            ):
                words = line.split()
                word_widths = [self.font.size(word)[0] for word in words]
                if len(words) > 1:
                    extra_width = max(0, content_width - sum(word_widths))
                    gap, remainder = divmod(extra_width, len(words) - 1)
                    x = x_left
                    for word_index, (word, word_width) in enumerate(
                        zip(words, word_widths)
                    ):
                        word_surf = get_text_surf(self.font, word, theme[self.k_fg])
                        surface.blit(word_surf, (x, y_top + round(index * line_height)))
                        x += word_width
                        if word_index < len(words) - 1:
                            x += gap + int(word_index < remainder)
                    continue

            text_surf = get_text_surf(self.font, cropped_line, theme[self.k_fg])
            if self.text_align is TextAlign.CENTRE:
                x = x_left + (content_width - text_surf.get_width()) // 2
            elif self.text_align is TextAlign.RIGHT:
                x = x_left + content_width - text_surf.get_width()
            else:
                x = x_left
            surface.blit(text_surf, (x, y_top + round(index * line_height)))

    def draw_default_border(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        if self.border_w and self.k_border is not None:
            pg.draw.rect(surface, theme[self.k_border], self.rect, width=self.border_w)

    def layout(self, rect: pg.Rect) -> None:
        self.assign_rect(rect)

    def draw_default(
            self,
            surface: pg.Surface,
            theme: SupportsGetItemColour,
            visible_rect: pg.Rect | None = None,
        ) -> None:
        if not self.visible:
            return

        if visible_rect and not self.rect.colliderect(visible_rect):
            return

        self.draw_primitive(surface, theme)
        self.draw_default_border(surface, theme)
