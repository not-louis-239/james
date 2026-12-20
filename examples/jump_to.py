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


from enum import Enum, auto

import pygame as pg

from james import (
    GUI,
    HAlign,
    HBox,
    Label,
    Panel,
    RectButton,
    SBox,
    ScrollableDisplay,
    TextAlign,
    VAlign,
    VBox,
)


class ThemeKey(Enum):
    BG = auto()
    FG = auto()
    CELL_BG = auto()
    TARGET_BG = auto()
    BUTTON_BG = auto()
    BORDER = auto()


THEME = {
    ThemeKey.BG: (28, 32, 40),
    ThemeKey.FG: (245, 245, 245),
    ThemeKey.CELL_BG: (54, 65, 82),
    ThemeKey.TARGET_BG: (36, 150, 100),
    ThemeKey.BUTTON_BG: (63, 104, 190),
    ThemeKey.BORDER: (125, 145, 170),
}

WINDOW_SIZE = (1120, 760)
GRID_ROWS = 14
GRID_COLUMNS = 12
CELL_SIZE = (140, 90)
CELL_GAP = 12
TARGET_ROW = 7
TARGET_COLUMN = 6


def main() -> None:
    pg.init()
    screen = pg.display.set_mode(WINDOW_SIZE)
    pg.display.set_caption("ScrollableDisplay.jump_to() visual test")

    title_font = pg.font.SysFont("Helvetica", 28)
    grid_font = pg.font.SysFont("Helvetica", 18)
    button_font = pg.font.SysFont("Helvetica", 18)
    note_font = pg.font.SysFont("Helvetica", 16)

    rows = []
    target: Panel | None = None
    for row in range(GRID_ROWS):
        cells = []
        for column in range(GRID_COLUMNS):
            is_target = row == TARGET_ROW and column == TARGET_COLUMN
            text = (
                f"JUMP TARGET\nROW {row + 1},\n COL {column + 1}"
                if is_target
                else f"ROW {row + 1},\n COL {column + 1}"
            )
            cell = Panel(
                Label(
                    text=text,
                    font=grid_font,
                    inset=8,
                    text_align=TextAlign.CENTRE,
                    k_fg=ThemeKey.FG,
                ),
                horiz_padding=8,
                vert_padding=8,
                k_bg=ThemeKey.TARGET_BG if is_target else ThemeKey.CELL_BG,
                k_border=ThemeKey.BORDER,
                border_w=2,
            )
            if is_target:
                target = cell
            cells.append(SBox(
                cell,
                forced_width=CELL_SIZE[0],
                forced_height=CELL_SIZE[1],
                strict=True,
            ))
        rows.append(HBox(*cells, gap=CELL_GAP))

    assert target is not None
    grid = VBox(*rows, gap=CELL_GAP)
    scrollable = ScrollableDisplay(
        grid,
        k_bg=ThemeKey.BG,
        k_border=ThemeKey.BORDER,
        border_w=2,
    )
    anchor_rows = []
    for valign in (VAlign.TOP, VAlign.CENTRE, VAlign.BOTTOM):
        buttons = []
        for halign in (HAlign.LEFT, HAlign.CENTRE, HAlign.RIGHT):
            buttons.append(RectButton(
                text=f"{halign.name[0]}/{valign.name[0]}",
                font=button_font,
                fixed_size=(76, 56),
                k_bg_colour=ThemeKey.BUTTON_BG,
                k_fg_colour=ThemeKey.FG,
                k_border_colour=ThemeKey.BORDER,
                border_w=2,
                on_click=lambda h=halign, v=valign: scrollable.jump_to(target, h, v),
            ))
        anchor_rows.append(HBox(*buttons, gap=8))
    anchor_controls = VBox(*anchor_rows, gap=8)

    title = Label(
        text="ScrollableDisplay.jump_to()",
        font=title_font,
        k_fg=ThemeKey.FG,
    )
    anchor_guide = Label(
        text="Columns: LEFT, CENTRE, RIGHT\nRows: TOP, CENTRE, BOTTOM",
        font=note_font,
        k_fg=ThemeKey.FG,
    )
    instructions = Label(
        text="Buttons are labelled H/V.\nThe green target starts \noutside the viewport.",
        font=note_font,
        k_fg=ThemeKey.FG,
    )

    gui = GUI(scrollable, anchor_controls, title, anchor_guide, instructions)
    gui.layout([
        pg.Rect(24, 72, 760, 640),
        pg.Rect(820, 220, 260, 190),
        pg.Rect(24, 20, 600, 40),
        pg.Rect(820, 150, 260, 50),
        pg.Rect(820, 440, 260, 100),
    ])

    clock = pg.time.Clock()
    running = True
    while running:
        dt_s = clock.tick(60) / 1_000.0
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            gui.handle_event(event)

        gui.update(dt_s)
        screen.fill(THEME[ThemeKey.BG])
        gui.draw(screen, THEME)
        pg.display.flip()

    pg.quit()


if __name__ == "__main__":
    main()
