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

from typing import TYPE_CHECKING

from pygame import Rect, Surface
from james.helpers.custom_types import DrawFunc, SupportsGetItemColour

if TYPE_CHECKING:
    from james.helpers.base_elem import Element


def default_renderer(surface: Surface, elem: Element, theme: SupportsGetItemColour, visible_rect: Rect | None = None) -> None:
    """This is the default renderer that James will use if the user does
    not set one. It calls the `draw_default` method on the given element."""

    if visible_rect is not None and not elem.rect.colliderect(visible_rect):
        return

    elem.draw_default(surface, theme, visible_rect)


DEFAULT_RENDERER: DrawFunc = default_renderer


def set_default_renderer(renderer: DrawFunc) -> None:
    """Set the renderer function that will be used
    in the constructors of `Element`s that render children
    when no `renderer=` parameter is provided in their constructors."""

    global DEFAULT_RENDERER
    DEFAULT_RENDERER = renderer
