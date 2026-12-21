from dataclasses import dataclass

from pygame import Surface, Rect

from james.helpers.custom_types import SupportsGetItemColour


@dataclass
class RenderContext:
    out_surface: Surface
    theme: SupportsGetItemColour
    clip_rect: Rect
