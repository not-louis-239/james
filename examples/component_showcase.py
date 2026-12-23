"""Interactive visual smoke test for James' built-in components.

Run with ``python examples/component_showcase.py`` from the repository root.
"""

from enum import Enum, auto

import pygame as pg

from james import (
    GUI,
    CircleButton,
    Collapsible,
    Divider,
    HAlign,
    HBox,
    InputBox,
    Label,
    Panel,
    PressAndHoldButton,
    RectButton,
    SBox,
    ScrollableDisplay,
    Scrollbar,
    Slider,
    Switch,
    Table,
    VBox,
)


class Key(Enum):
    BACKGROUND = auto()
    PANEL = auto()
    SURFACE = auto()
    SURFACE_HOVER = auto()
    SURFACE_ACTIVE = auto()
    TEXT = auto()
    MUTED = auto()
    ACCENT = auto()
    BORDER = auto()


THEME = {
    Key.BACKGROUND: (25, 29, 39),
    Key.PANEL: (37, 43, 56),
    Key.SURFACE: (53, 62, 79),
    Key.SURFACE_HOVER: (68, 80, 101),
    Key.SURFACE_ACTIVE: (82, 98, 125),
    Key.TEXT: (238, 242, 249),
    Key.MUTED: (166, 178, 198),
    Key.ACCENT: (113, 194, 255),
    Key.BORDER: (83, 98, 120),
}


# XXX: Fix: PressAndHoldButton can still accumulate progress when the pointer
# goes over it even if it is focusing on a different element, even though
# when its' progress is full, it correctly doesn't trigger a click event.


def main() -> None:
    pg.init()
    screen = pg.display.set_mode((1120, 760), pg.RESIZABLE)
    pg.display.set_caption("James component showcase")
    clock = pg.time.Clock()
    font = pg.font.SysFont("Arial", 18)
    small = pg.font.SysFont("Arial", 15)
    title = pg.font.SysFont("Arial", 28, bold=True)

    status = Label(
        text="Ready - click controls, type in the input, scroll the list.",
        font=small,
        k_fg=Key.MUTED,
    )
    value = Label(font=font, k_fg=Key.ACCENT)
    signed_value = Label(font=font, k_fg=Key.ACCENT)

    def set_level(position: float) -> None:
        value.set_text(f"{position:.0%}")

    def set_signed_level(position: float) -> None:
        signed_value.set_text(f"{position:+.0%}")

    def button(text: str, callback) -> RectButton:
        return RectButton(
            text=text,
            font=small,
            inset=9,
            k_bg_colour=Key.SURFACE,
            k_bg_hovered=Key.SURFACE_HOVER,
            k_bg_pressed=Key.SURFACE_ACTIVE,
            k_fg_colour=Key.TEXT,
            on_click=callback,
        )

    input_box = InputBox(
        font=font,
        inset=9,
        sentinel_text="Type here…",
        k_fg_colour=Key.TEXT,
        k_bg_colour=Key.SURFACE,
        k_border_colour=Key.BORDER,
        k_cursor=Key.ACCENT,
        border_w=1,
    )

    scroll_content = VBox(
        *[
            Label(
                text=f"Scrollable row {n:02d} — wheel or drag the bar",
                font=small,
                inset=8,
                k_fg=Key.TEXT,
                k_bg=Key.SURFACE if n % 2 else Key.PANEL,
            )
            for n in range(1, 19)
        ],
        gap=3,
    )
    scroll = ScrollableDisplay(
        scroll_content,
        flex=1,
        k_bg=Key.PANEL,
        k_border=Key.BORDER,
        border_w=1,
        fade_h=10
    )
    scrollbar = Scrollbar(
        tied_to=scroll,
        bar_thickness=12,
        groove_thickness=16,
        k_bar=Key.ACCENT,
        k_bar_hovered=Key.TEXT,
        k_bar_pressed=Key.TEXT,
        k_groove=Key.SURFACE,
    )
    scroll_and_bar = HBox(scroll, scrollbar, gap=8, flex=1)

    table = Table(
        [
            [
                Label(text="Name", font=small, k_fg=Key.ACCENT, flex=1.0),
                Label(text="State", font=small, k_fg=Key.ACCENT, flex=1.0),
            ],
            [
                Label(text="Input", font=small, k_fg=Key.TEXT, flex=1.0),
                Label(text="Keyboard focus", font=small, k_fg=Key.MUTED, flex=1.0),
            ],
            [
                Label(text="Button", font=small, k_fg=Key.TEXT, flex=1.0),
                Label(text="Clickable", font=small, k_fg=Key.MUTED, flex=1.0),
            ],
            [
                Label(text="Slider", font=small, k_fg=Key.TEXT, flex=1.0),
                Label(text="Draggable", font=small, k_fg=Key.MUTED, flex=1.0),
            ],
        ],
        column_gap=24,
        row_gap=12
    )

    collapsible = Collapsible(
        trigger=button("Toggle collapsible details", lambda: collapsible.toggle()),
        content=Panel(
            Label(
                text="Collapsible content is laid out when opened.",
                font=small,
                inset=8,
                k_fg=Key.MUTED,
                k_bg=Key.PANEL,
            ),
            k_bg=Key.PANEL,
        ),
        gap=5,
    )

    circle = CircleButton(
        r=23,
        text="C",
        font=font,
        k_bg_colour=Key.SURFACE,
        k_bg_hovered=Key.SURFACE_HOVER,
        k_fg_colour=Key.ACCENT,
        k_border_colour=Key.BORDER,
        border_w=2,
        on_click=lambda: status.set_text("CircleButton clicked."),
    )
    hold = PressAndHoldButton(
        r=23,
        text="H",
        font=font,
        hold_duration_secs=1.2,
        k_bg_colour=Key.SURFACE,
        k_bg_hovered=Key.SURFACE_HOVER,
        k_fg_colour=Key.TEXT,
        k_fg_arc=Key.ACCENT,
        k_border_colour=Key.BORDER,
        border_w=3,
        on_click=lambda: status.set_text("PressAndHoldButton completed."),
    )

    left_column = VBox(
        Label(text="James components", font=title, k_fg=Key.TEXT),
        Label(
            text="A visual test bench for the built-in elements",
            font=small,
            k_fg=Key.MUTED,
        ),
        Divider(k_fg=Key.BORDER, thickness=1),
        Label(text="Interactive controls", font=font, k_fg=Key.ACCENT),
        HBox(
            button("RectButton", lambda: status.set_text("RectButton clicked.")),
            circle,
            hold,
            gap=10,
        ),
        HBox(
            SBox(Label(text="Slider", font=small, k_fg=Key.TEXT)),
            SBox(value, forced_width=100, h_align=HAlign.LEFT),
            Slider(
                flex=1,
                groove_thickness=5,
                knob_size=18,
                k_groove_base=Key.SURFACE,
                k_groove_hovered=Key.SURFACE_HOVER,
                k_groove_active=Key.SURFACE_ACTIVE,
                k_groovefill_base=Key.ACCENT,
                k_knob_base=Key.TEXT,
                k_knob_hovered=Key.ACCENT,
                k_knob_active=Key.ACCENT,
                value_getter=lambda p: p,
                on_updated=set_level,
                initial_position=0.5,
                labels={0: "0%", 0.25: "25%", 0.5: "50%", 0.75: "75%", 1: "100%"},
                label_font=small,
                k_labels=Key.MUTED,
                marker_positions=[0, 0.25, 0.5, 0.75, 1],
                marker_length=4,
                k_marker=Key.BORDER,
                label_offset=(0, 8),
            ),
            gap=10,
        ),
        HBox(
            SBox(Label(text="Signed Slider", font=small, k_fg=Key.TEXT)),
            SBox(signed_value, forced_width=100, h_align=HAlign.LEFT),
            Slider(
                flex=1,
                groove_thickness=5,
                knob_size=18,
                k_groove_base=Key.SURFACE,
                k_groove_hovered=Key.SURFACE_HOVER,
                k_groove_active=Key.SURFACE_ACTIVE,
                k_groovefill_base=Key.ACCENT,
                k_knob_base=Key.TEXT,
                k_knob_hovered=Key.ACCENT,
                k_knob_active=Key.ACCENT,
                value_getter=lambda p: p * 2 - 1,
                on_updated=set_signed_level,
                initial_position=0.5,
                pivot_position=0.5,
                marker_thickness=4,
                marker_length=12,
                k_marker=Key.SURFACE_ACTIVE,
                labels={0: "−100%", 0.5: "0", 1: "+100%"},
                label_font=small,
                k_labels=Key.MUTED,
                label_offset=(0, 10),
            ),
            Switch(
                k_bg_colour=Key.SURFACE,
                k_bg_hovered=Key.SURFACE_HOVER,
                k_bg_pressed=Key.SURFACE_ACTIVE,
                k_bg_activated_colour=Key.ACCENT,
                k_bg_activated_hovered=Key.ACCENT,
                k_bg_activated_pressed=Key.ACCENT,
                k_fg_colour=Key.TEXT,
                k_border_colour=Key.TEXT,
                border_w=2,
            ),
            gap=10,
        ),
        input_box,
        collapsible,
        Divider(k_fg=Key.BORDER, thickness=1),
        Label(text="Table", font=font, k_fg=Key.ACCENT),
        table,
        Label(text="ScrollableDisplay + Scrollbar", font=font, k_fg=Key.ACCENT),
        scroll_and_bar,
        status,
        gap=12,
        flex=1,
    )

    # Keep the panel as the layer root so its child receives the window bounds.
    showcase = Panel(
        left_column,
        horiz_padding=20,
        vert_padding=18,
        k_bg=Key.PANEL,
        k_border=Key.BORDER,
        border_w=1,
    )
    gui = GUI(showcase)

    running = True
    while running:
        dt_s = clock.tick(60) / 1000
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            gui.handle_event(event)

        gui.layout(screen.get_rect().inflate(-24, -24))
        gui.update(dt_s)
        screen.fill(THEME[Key.BACKGROUND])
        gui.draw(screen, THEME)
        pg.display.flip()

    pg.quit()


if __name__ == "__main__":
    main()
