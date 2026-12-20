from enum import Enum, auto

import pygame as pg

from james import Slider, Panel, GUI, Label, HBox, Spacer, VBox, SBox, HAlign


PADDING = 16
FORCED_LABEL_WIDTH = 300

GROOVE_THICKNESS = 4
KNOB_SIZE = 16


class ThemeKey(Enum):
    BG = auto()
    BG_ELEMS = auto()
    BG_ELEMS_HOVERED = auto()
    BG_ELEMS_ACTIVE = auto()
    FG = auto()
    FG_HOVERED = auto()
    FG_ACTIVE = auto()
    FG_ACCENT = auto()


THEME: dict[ThemeKey, tuple[int, int, int]] = {
    ThemeKey.BG: (61, 67, 84),
    ThemeKey.BG_ELEMS: (90, 96, 115),
    ThemeKey.BG_ELEMS_HOVERED: (101, 107, 128),
    ThemeKey.BG_ELEMS_ACTIVE: (112, 118, 141),
    ThemeKey.FG: (255, 245, 209),
    ThemeKey.FG_HOVERED: (255, 202, 13),
    ThemeKey.FG_ACTIVE: (255, 226, 122),
    ThemeKey.FG_ACCENT: (201, 135, 255),
}


def value_getter(f: float) -> float:
    return -5 + 45 * f


def main():
    pg.init()

    font = pg.font.SysFont("Helvetica", 24)

    screen = pg.display.set_mode((800, 600))
    pg.display.set_caption("James Slider Example")

    clock = pg.time.Clock()
    running = True

    value_label = Label(
        font=font,
        k_fg=ThemeKey.FG_ACCENT,
    )

    gui = GUI(
        Panel(
            VBox(
                Spacer(),
                HBox(
                    Label(
                        text="Temperature: ",
                        font=font,
                        k_fg=ThemeKey.FG,
                    ),
                    SBox(
                        value_label,
                        forced_width=FORCED_LABEL_WIDTH,
                        h_align=HAlign.LEFT
                    ),
                    Slider(
                        groove_thickness=GROOVE_THICKNESS,
                        knob_size=KNOB_SIZE,
                        k_groove_base=ThemeKey.BG_ELEMS,
                        k_groove_hovered=ThemeKey.BG_ELEMS_HOVERED,
                        k_groove_active=ThemeKey.BG_ELEMS_ACTIVE,
                        k_knob_base=ThemeKey.FG,
                        k_knob_hovered=ThemeKey.FG_HOVERED,
                        k_knob_active=ThemeKey.FG_ACTIVE,
                        value_getter=value_getter,
                        on_updated=lambda t: value_label.set_text(f"{t:.2f}°C")
                    ),
                    gap=PADDING
                ),
                Spacer(),
            ),
            horiz_padding=PADDING,
            vert_padding=PADDING,
            k_bg=ThemeKey.BG
        ),
    )

    gui.layout(pg.display.get_surface().get_rect())  # type: ignore

    while running:
        dt_s = clock.tick(60) / 1_000.0
        events = pg.event.get()

        for ev in events:
            if ev.type == pg.QUIT:
                running = False

            gui.handle_event(ev)

        gui.update(dt_s)
        gui.draw(screen, THEME)
        gui.layout(pg.display.get_surface().get_rect())  # type: ignore
        pg.display.flip()

    pg.quit()


if __name__ == "__main__":
    main()
