from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

from pygame import Rect, Surface

from james.helpers.custom_types import SupportsGetItemColour

if TYPE_CHECKING:
    from james.helpers.base_elem import Element


@dataclass
class RenderContext:
    """
    Args:
        out_surface (pygame.Surface):
            The surface to render to.
        theme (SupportsGetItemColour):
            The theme to use for rendering.
        clip_rect (pygame.Rect):
            The rect to clip the rendering to. Any elements that are
            entirely out of this rectangle will not be rendered.
    """

    out_surface: Surface
    theme: SupportsGetItemColour
    clip_rect: Rect


class DrawFunc(Protocol):
    def __call__(self, elem: Element, render_ctx: RenderContext) -> None:
        ...
