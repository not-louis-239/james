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


from collections.abc import Iterator

from pygame import Rect

from james.ctx import RenderContext
from james.helpers.base_elem import Element


class Group[K](Element[K]):
    """A group of elements that aren't necessarily connected.
    When laid out, no children will be arranged."""

    def __init__(
            self, *children: Element,
            flex: float = 1.0,
            hover_tooltip: Element | None = None,
        ) -> None:
        super().__init__(flex=flex, hover_tooltip=hover_tooltip)
        self.children = list(children)  # type: ignore

    def __getitem__(self, index: int) -> Element:
        return self.children[index]

    def __iter__(self) -> Iterator[Element]:
        yield from self.children

    def preferred_size(self) -> tuple[int, int]:
        """A group without spatially connected elements has no intrinsic size."""
        return (0, 0)

    def layout(self, rect: Rect) -> None:
        self.assign_rect(rect)

    def draw_default(self, render_ctx: RenderContext) -> None:
        if not self.visible or not render_ctx.clip_rect.colliderect(self.rect):
            return

        for child in self.children:
            if child.rect.colliderect(render_ctx.clip_rect):
                child.draw_default(render_ctx)
