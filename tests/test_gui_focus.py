import unittest

import pygame as pg

from james.elements.containers.scrollable_display import ScrollableDisplay
from james.gui.gui_cls import GUI
from james.helpers.base_elem import Element


class Probe(Element):
    def __init__(
            self, rect: tuple[int, int, int, int], *,
            focusable: bool = False, consume_mouse_down: bool = True
        ) -> None:
        super().__init__(interactive=True)
        self.rect = pg.Rect(rect)
        self.focusable = focusable
        self.consume_mouse_down = consume_mouse_down

    def preferred_size(self) -> tuple[int, int]:
        return self.rect.size

    def draw_default(self, surface, theme, visible_rect=None) -> None:
        pass

    def handle_event(self, event: pg.Event) -> bool:
        return (
            event.type == pg.MOUSEBUTTONDOWN
            and self.consume_mouse_down
            and self.rect.collidepoint(event.pos)
        )


class GUIFocusTests(unittest.TestCase):
    def test_scrolling_does_not_clear_focus(self) -> None:
        focused = Probe((0, 0, 20, 20), focusable=True)
        content = Probe((0, 0, 20, 100))
        scrollable = ScrollableDisplay(content)
        scrollable.layout(pg.Rect(30, 0, 20, 20))
        gui = GUI(focused, scrollable)

        gui.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(5, 5), button=1))
        consumed = gui.handle_event(
            pg.event.Event(pg.MOUSEWHEEL, x=0, y=-1, pos=(35, 5))
        )

        self.assertTrue(consumed)
        self.assertIs(gui.focused, focused)

    def test_consumed_click_on_nonfocusable_element_keeps_focus(self) -> None:
        focused = Probe((0, 0, 20, 20), focusable=True)
        clickable = Probe((30, 0, 20, 20))
        gui = GUI(focused, clickable)
        gui.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(5, 5), button=1))

        gui.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(35, 5), button=1))

        self.assertIs(gui.focused, focused)

    def test_consumed_click_on_focusable_element_transfers_focus(self) -> None:
        first = Probe((0, 0, 20, 20), focusable=True)
        second = Probe((30, 0, 20, 20), focusable=True)
        gui = GUI(first, second)
        gui.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(5, 5), button=1))

        gui.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(35, 5), button=1))

        self.assertIs(gui.focused, second)


if __name__ == "__main__":
    unittest.main()
