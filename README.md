# James

*Just A Modular Element Structure*

**Version**: 0.3.2

*James* is a rectless construction GUI library for Pygame that contains various classes for common element types with default draw functions. In essence, James lets you describe what your UI contains without calculating where everything goes.

For example, consider this example from the examples/ directory:

```py
gui = GUI(
    Panel(
        VBox(
            Spacer(),
            HBox(
                Spacer(),
                Label(
                    text="Foo Bar",
                    inset=PADDING,
                    font=title_font,
                    k_fg=ThemeKey.FG
                ),
                Spacer(),
            ),
            Spacer(),
            HBox(
                RectButton(
                    text="Begin",
                    font=button_font,
                    inset=PADDING,
                    k_bg_colour=ThemeKey.BG_BUTTON,
                    k_bg_hovered=ThemeKey.BG_BUTTON_HOVERED,
                    k_bg_pressed=ThemeKey.BG_BUTTON_PRESSED,
                    k_fg_colour=ThemeKey.FG,
                    flex=1,
                ),
                RectButton(
                    text="Quit",
                    font=button_font,
                    inset=PADDING,
                    k_bg_colour=ThemeKey.BG_BUTTON,
                    k_bg_hovered=ThemeKey.BG_BUTTON_HOVERED,
                    k_bg_pressed=ThemeKey.BG_BUTTON_PRESSED,
                    k_fg_colour=ThemeKey.FG,
                    flex=1,
                ),
                gap=PADDING,
            ),
            Spacer(),
            gap=PADDING,
        ),
        horiz_padding=PADDING,
        vert_padding=PADDING,
    )
)
```

No ugly `pygame.Rect`s in the constructors.

Then simply do:

```py
gui.layout(pg.Rect(0, 0, window_width, window_height))
```

...when you want to resize your stuff. No calculating finicky arithmetic when a user wants to make their window bigger.

## Why James?

James separates "what is this element?" from "where does it go?". You can construct elements without passing in any `pygame.Rect`s. Such as:

```py
    panel = Panel(
        VBox(
            bar := HealthBar(
                flex=1,
                k_bg="bg",
                k_fg_high="fg_high",
                k_fg_low="fg_low",
                k_border="border",
                k_fg_text="fg",
                border_w=2,
                current_health=80,
                max_health=100,
                font=font,
                inset=15
            ),
            HBox(
                damage_button := RectButton(
                    flex=1,
                    text="Take Damage",
                    k_bg_colour="bg",
                    k_bg_hovered="bg_hovered",
                    k_bg_pressed="bg_pressed",
                    k_fg_colour="fg",
                    font=font,
                    inset=15,
                ),
                heal_button := RectButton(
                    flex=1,
                    text="Heal",
                    k_bg_colour="bg",
                    k_bg_hovered="bg_hovered",
                    k_bg_pressed="bg_pressed",
                    k_fg_colour="fg",
                    font=font,
                    inset=15,
                ),
                gap=30,
            ),
            gap=30,
        ),
        horiz_padding=30,
        vert_padding=30,
    )
```

The application can supply a single `pygame.Rect` to lay out every GUI layer, or a list with one rectangle (or `None`) per layer. `None` leaves that layer's current layout unchanged.

```py
    gui = GUI(panel)
    gui.layout([pg.Rect(0, 0, WN_W, WN_H)])
```

James calculates the rectangles of each descendant in the element hierarchy based on available space, intrinsic sizes (from element content), padding, flex, shrink (if there is a space shortage).

### Custom Elements

James elements are designed to be easily extensible via normal Python class inheritance, e.g.:

```py

import pygame
import james

class HealthBar[K](james.Element[K]):
    ...
```

This allows for easy customisation and control over adding new elements.
To create a custom element, define the following:

```py
    def preferred_size(self) -> tuple[int, int]:
        """How big the UI element should be if there are no constraints."""

    def layout(self, rect: pygame.Rect) -> None:
        """Assign the rect to `self` and divide space between
        any potential children of `self`."""
        
        # Call this method to bind the `rect` to `self` and
        # reset `self.layout_dirty` to False.
        self.assign_rect(rect)

        # Then your custom layout code for any children goes here.

    def draw(self, render_ctx: james.RenderContext) -> None:
        """Draw using the supplied output surface and theme.
        `self.k_*` attributes retrieve colours from the theme."""
        pygame.draw.rect(
            render_ctx.out_surface,
            render_ctx.theme[self.k_bg],
            self.rect,
        )
```

`RenderContext` supplies `out_surface`, `theme`, and `clip_rect`; custom drawing methods receive this context. 

`GUI.handle_event(event)` returns `True` if an element consumed the event, otherwise, it returns `False`. 

Keyboard events go to the most recently clicked focusable element; consumed pointer events on nonfocusable elements leave that focus unchanged.

## Tests

Install pytest in the development environment, then run all test scripts named `test_*.py` with:

```sh
python3 tests/run_all_tests.py
```

### Rectless Construction

When an element is created, its size and final position are often not yet known, or tedious to calculate by hand for complicated layouts. It may depend on:
* parents
* siblings
* window space
* intrinsic content size
* flex, if there is excess space
* shrink, if there is not enough space
* padding and gaps
* mouse position if it's a hover element
* scrolling

Thus, James requires no descendant rectangles while constructing elements. Instead, element rect calculation is delegated to when `Element.layout` is called and available space is known.

## Dependencies

Intended for use with Pygame if used as part of a larger (Pygame) project. Hence:
- Pygame-ce (developed with v2.5.8)
- Python (developed with v3.14.0)
See `requirements.txt` for more details.

## Installation

To install `james` into your Python packages or current virtual environment, run `pip install git+https://github.com/not-louis-239/james` in your terminal.

Then to use James objects:

```py
import james
```

or

```py
from james import HBox, VBox, Panel, GUI, ...
```

## Examples

See [examples](./examples/) for some example scripts and classes that use or inherit from James components.

## Licence

Licensed under the Apache Licence v2.0. See [LICENCE.md](./LICENCE.md) for the full licence text.
