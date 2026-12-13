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

from typing import TYPE_CHECKING, Protocol

from pygame import Surface, Rect

if TYPE_CHECKING:
    from james.helpers.base_elem import Element


class DrawFunc(Protocol):
    def __call__(
            self,
            surface: Surface,
            elem: Element,
            theme: SupportsGetItemColour,
            visible_rect: Rect | None = None
        ) -> None:
        ...


type Colour = tuple[int, int, int] | tuple[int, int, int, int]
type IntCoord2 = tuple[int, int]  # e.g. (width, height)


# For theming, James supports any object `obj`
# that can be indexed like `obj[K]` to return a `Colour`.
class SupportsGetItemColour[K](Protocol):
    def __getitem__(self, key: K, /) -> Colour: ...
