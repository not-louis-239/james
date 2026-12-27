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


from dataclasses import dataclass
from functools import lru_cache
from math import ceil
from typing import overload

import pygame as pg

from james._internals.constants import DUMMY_BLACK
from james.helpers.base_elem import Element
from james.helpers.custom_types import Colour, IntCoord2, RGBColour
from james.helpers.enums import TextAlign


@dataclass(kw_only=True)
class AmbientMessage:
    text: str = ""
    colour: Colour = (0, 0, 0)
    duration: float = 0.0

    def set_msg(self, text: str, colour: Colour, duration: float) -> None:
        self.text = text
        self.colour = colour
        self.duration = duration

    def clear(self) -> None:
        self.set_msg("", DUMMY_BLACK, 0.0)

    def update(self, dt_s: float) -> None:
        self.duration = max(0, self.duration - dt_s)
        if not self.active:
            self.clear()

    @property
    def active(self) -> bool:
        return self.duration > 0


def crop_text_to_fit(text: str, font: pg.font.Font, maxwidth: int) -> str:
    """Truncate the text string to fit within a given width.
    Truncates with '...' at the end if necessary.
    Returns an empty string if even an ellipsis doesn't fit."""

    if font.size(text)[0] <= maxwidth:  # font.size(...) returns (width, height)
        return text

    ELLIPSIS_CHAR = '…'
    if font.size(ELLIPSIS_CHAR)[0] > maxwidth:
        return ""

    known_good = ""

    # Try to test increasingly large strings of the original text
    # plus the ellipsis, until one is greater than maxwidth
    # then return the last known-good string

    for char in text:
        test_text = known_good + char + ELLIPSIS_CHAR
        if font.size(test_text)[0] > maxwidth:
            return known_good + ELLIPSIS_CHAR
        known_good += char

    return known_good


def get_multiline_text_size(
        text: str, font: pg.font.Font, inset: int = 0,
        line_spacing: float = 1.0
    ) -> tuple[int, int]:
    """Return the size of multiline text, including its inset."""
    lines = text.split("\n")
    text_w = max(font.size(line)[0] for line in lines)
    text_h = font.get_height() + (len(lines) - 1) * font.get_height() * line_spacing
    return text_w + 2 * inset, ceil(text_h) + 2 * inset


def draw_multiline_text(
        surface: pg.Surface, text: str, font: pg.font.Font, colour: Colour,
        rect: pg.Rect, inset: int = 0, text_align: TextAlign = TextAlign.LEFT,
        line_spacing: float = 1.0
    ) -> None:
    """Draw multiline text within a rectangle using label alignment rules."""
    lines = text.split("\n")
    content_width = max(0, rect.width - 2 * inset)
    line_height = font.get_height() * line_spacing
    x_left = rect.x + inset
    y_top = rect.y + inset

    for index, line in enumerate(lines):
        cropped_line = crop_text_to_fit(line, font, content_width)
        if not cropped_line:
            continue

        if text_align is TextAlign.JUSTIFY and index < len(lines) - 1 and cropped_line == line:
            words = line.split()
            word_widths = [font.size(word)[0] for word in words]
            if len(words) > 1:
                extra_width = max(0, content_width - sum(word_widths))
                gap, remainder = divmod(extra_width, len(words) - 1)
                x = x_left
                for word_index, (word, word_width) in enumerate(zip(words, word_widths)):
                    surface.blit(get_text_surf(font, word, colour), (x, y_top + round(index * line_height)))
                    x += word_width
                    if word_index < len(words) - 1:
                        x += gap + int(word_index < remainder)
                continue

        text_surf = get_text_surf(font, cropped_line, colour)
        if text_align is TextAlign.CENTRE:
            x = x_left + (content_width - text_surf.get_width()) // 2
        elif text_align is TextAlign.RIGHT:
            x = x_left + content_width - text_surf.get_width()
        else:
            x = x_left
        surface.blit(text_surf, (x, y_top + round(index * line_height)))


def _tokenise(text: str) -> list[str]:
    return text.split()


def wrap_text(text: str, font: pg.font.Font, maxwidth: int) -> list[str]:
    """Wrap text to fixed-size rows each. This could be useful in something
    like a text box display where text wrapping is needed.
    Returns a list of text lines, each no wider than `maxwidth`."""

    if font.size(text)[0] < maxwidth:
        return [text]

    # tokens are required so that the wrapping doesn't cut words in half
    tokens = _tokenise(text)

    space_left = maxwidth
    lines: list[str] = []
    current_line: str = ""
    pos = 0

    while pos < len(tokens):
        tok_width = font.size(tokens[pos])[0]

        if tok_width > maxwidth:
            # cut a token up into characters if it's hopelessly wide
            # to fit inside `maxwidth`
            # then we have to recalculate tok_width
            tokens[pos:pos + 1] = iter(tokens[pos])
            tok_width = font.size(tokens[pos])[0]

        if tok_width > space_left:
            lines.append(current_line)
            current_line = ""
            space_left = maxwidth

            # consume trailing spaces
            while tokens[pos].isspace():
                pos += 1
            continue
        else:
            space_left -= tok_width
            current_line += tokens[pos]
            pos += 1

    # add the current line
    if current_line and not current_line.isspace():
        lines.append(current_line)

    return lines


def resize_to_fit(dims: tuple[float, float], bounding_box: tuple[float, float]) -> tuple[float, float]:
    """Calculates the largest dimensions that are in proportion
    with `dims` that fits cleanly into the `bounding_box`."""

    x1, y1 = dims
    x2, y2 = bounding_box

    x_ratio = x2 / x1
    y_ratio = y2 / y1

    scale_factor = min(x_ratio, y_ratio)
    return x1 * scale_factor, y1 * scale_factor


@lru_cache(maxsize=1024)
def get_text_surf(font: pg.font.Font, text: str, colour: Colour):
    """Just a wrapper around pg.font.Font().render() with caching.
    Perhaps this will be helpful and improve performance slightly.

    Since @lru_cache seems to obscure type information,
    the parameters are, in this order:
        - font: pg.font.Font
        - text: str
        - colour: Colour
    where Colour = tuple[int, int, int] | tuple[int, int, int, int]"""

    return font.render(text, True, colour)


def make_tinted_scaled_surface(surface: pg.Surface, colour: Colour, size: IntCoord2 | None = None) -> pg.Surface:
    """Tints the given surface with a given colour and resizes it using
    pg.transform.scale() if a size is provided."""
    tinted = surface.copy()
    colour_surface = pg.Surface(tinted.get_size(), pg.SRCALPHA)
    colour_surface.fill(colour)
    tinted.blit(colour_surface, (0, 0), special_flags=pg.BLEND_RGBA_MULT)

    if size:
        tinted = pg.transform.scale(tinted, size)

    return tinted


def draw_translucent_rect(
        surface: pg.Surface,
        colour: Colour,
        rect: pg.Rect | tuple[int, int, int, int]
    ) -> None:
    """Draw a borderless `rect` with a colour of `colour` onto the given `surface`,
    using a separate surface if required to properly handle transparency."""

    if len(colour) == 3 or colour[3] == 255:
        pg.draw.rect(surface, colour, rect)
        return

    rect_size = rect.size if isinstance(rect, pg.Rect) else rect[2:4]
    rect_topleft = rect.topleft if isinstance(rect, pg.Rect) else rect[:2]

    coloured_surface = pg.Surface(rect_size, pg.SRCALPHA)
    coloured_surface.fill(colour)
    surface.blit(coloured_surface, rect_topleft)


@overload
def clamp(val: int, low: int, high: int) -> int: ...
@overload
def clamp(val: float, low: float, high: float) -> float: ...
def clamp(val: float, low: float, high: float) -> float:
    """Clamp a value between `low` and `high`."""
    return max(min(val, high), low)


def contains_element(container: Element, target: Element) -> bool:
    """Check if a container contains a target element.
    If the container and target are the same element, return True."""

    if container is target:
        return True

    for child in container.children:
        if contains_element(child, target):
            return True

    return False


def lerp(a: float, b: float, t: float) -> float:
    """Linearly interpolate between two values."""
    return a + (b - a) * t


def smoothstep(a: float, b: float, t: float) -> float:
    """Smoothstep between two values. Usually appears more smooth than `lerp()`."""
    t = clamp(t, 0, 1)
    weight = t * t * (3 - 2 * t)
    return a + (b - a) * weight


@overload
def lerp_colours(c1: RGBColour, c2: RGBColour, t: float) -> RGBColour: ...
@overload
def lerp_colours(c1: Colour, c2: Colour, t: float) -> Colour: ...
def lerp_colours(c1: Colour, c2: Colour, t: float) -> Colour:
    # If they're both RGB colours, don't introduce alpha channel.
    if len(c1) == len(c2) == 3:
        return (
            int(lerp(c1[0], c2[0], t)),
            int(lerp(c1[1], c2[1], t)),
            int(lerp(c1[2], c2[2], t)),
        )

    # Normalise RGB colours to RGBA then lerp the alpha channel as well.
    c1 = (c1[0], c1[1], c1[2], (c1[3] if len(c1) > 3 else 255))
    c2 = (c2[0], c2[1], c2[2], (c2[3] if len(c2) > 3 else 255))

    return (
        int(lerp(c1[0], c2[0], t)),
        int(lerp(c1[1], c2[1], t)),
        int(lerp(c1[2], c2[2], t)),
        int(lerp(c1[3], c2[3], t)),
    )


def smoothstep_colours(c1: Colour, c2: Colour, t: float) -> Colour:
    """Smoothstep between two colours."""
    weight = smoothstep(0, 1, t)

    # Use lerp because `weight` is already smoothstepped
    return lerp_colours(c1, c2, weight)
