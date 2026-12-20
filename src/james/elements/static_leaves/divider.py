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

from james.helpers.base_elem import Element
from james.helpers.custom_types import SupportsGetItemColour
from james.helpers.enums import Axis


class Divider[K](Element[K]):
    """A dividing line that can be used to visually separate
    sections of a UI."""

    def __init__(
            self, *,
            flex: float = 1.0,
            orientation: Axis = Axis.HORIZONTAL,
            k_fg: K, thickness: int = 2,
            hover_tooltip: Element | None = None,
        ) -> None:
        """Divider's `orientation` represents the axis along which it
        divides content, not the axis along which its visual line travels."""

        super().__init__(flex=flex, hover_tooltip=hover_tooltip, interactive=True)

        self.orientation = orientation
        self.k_fg = k_fg
        self.thickness = thickness

    def flex_for(self, axis: Axis) -> float:
        if axis == self.orientation:
            return 0
        return self.flex

    def preferred_size(self) -> tuple[int, int]:
        """A divider is a visual decoration with no inherent width nor
        inherent height. Therefore, it's preferred size is 0 on the
        axis along which it is oriented, and its width along the other one."""

        if self.orientation == Axis.VERTICAL:
            return (0, self.thickness)
        return (self.thickness, 0)

    def layout(self, rect: pg.Rect) -> None:
        if self.orientation == Axis.VERTICAL:
            height = min(self.thickness, rect.height)
            rect = pg.Rect(rect.x, rect.centery - height // 2, rect.width, height)
        else:
            width = min(self.thickness, rect.width)
            rect = pg.Rect(rect.centerx - width // 2, rect.y, width, rect.height)

        self.assign_rect(rect)

    def draw_primitive(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        pg.draw.rect(surface, theme[self.k_fg], self.rect)

    def draw_default(
            self,
            surface: pg.Surface,
            theme: SupportsGetItemColour,
            visible_rect: pg.Rect | None = None,
        ) -> None:
        if not self.visible:
            return

        if visible_rect and not visible_rect.colliderect(self.rect):
            return

        self.draw_primitive(surface, theme)
