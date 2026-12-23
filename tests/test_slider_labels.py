import pygame as pg
import pytest

from james.ctx import RenderContext
from james.elements.interactive_leaves.slider import Slider
from james.helpers.enums import Axis, SliderStyle


@pytest.mark.parametrize("axis", [Axis.HORIZONTAL, Axis.VERTICAL])
@pytest.mark.parametrize("style", [SliderStyle.CIRCLE, SliderStyle.SQUARE])
def test_slider_labels_render_within_bounds(axis, style):
    pg.font.init()
    font = pg.font.Font(None, 16)
    slider = Slider(
        groove_thickness=4,
        knob_size=12,
        k_groove_base="groove",
        k_knob_base="knob",
        value_getter=lambda p: p,
        on_updated=lambda _: None,
        orientation=axis,
        style=style,
        labels={0: "Low", 1: "High"},
        label_font=font,
        k_labels="label",
        label_offset=(8, 8),
    )
    bounds = pg.Rect(0, 0, 180, 60) if axis == Axis.HORIZONTAL else pg.Rect(0, 0, 60, 180)
    slider.layout(bounds)
    surface = pg.Surface(bounds.size)
    theme = {"groove": (50, 50, 50), "knob": (100, 100, 100), "label": (255, 0, 0)}
    slider.draw(RenderContext(surface, theme, bounds))
    assert any(surface.get_at((x, y)).r > 150 for x in range(bounds.width) for y in range(bounds.height))
    width, height = slider.preferred_size()
    assert width > 12 if axis == Axis.VERTICAL else height > 12


def test_slider_labels_require_font():
    with pytest.raises(ValueError, match="label_font"):
        Slider(
            groove_thickness=4, knob_size=12, k_groove_base="groove",
            k_knob_base="knob", value_getter=lambda p: p,
            on_updated=lambda _: None, labels={0: "Low"},
        )
