import pygame as pg

from james.elements.containers.alignment_boxes import HBox, VBox
from james.elements.static_leaves.divider import Divider
from james.elements.static_leaves.spacer import Spacer
from james.helpers.enums import Axis


def test_horizontal_divider_flexes_only_vertically() -> None:
    divider = Divider(k_fg="fg", orientation=Axis.HORIZONTAL)

    assert divider.flex_for(Axis.HORIZONTAL) == 0
    assert divider.flex_for(Axis.VERTICAL) == 1

    HBox(divider).layout(pg.Rect(0, 0, 100, 20))

    assert divider.rect == pg.Rect(0, 0, 2, 20)

    spacer = Spacer()
    VBox(divider, spacer).layout(pg.Rect(0, 0, 100, 20))

    assert divider.rect == pg.Rect(49, 0, 2, 10)
    assert spacer.rect == pg.Rect(0, 10, 100, 10)

def test_vertical_divider_flexes_only_horizontally() -> None:
    divider = Divider(k_fg="fg", orientation=Axis.VERTICAL)

    assert divider.flex_for(Axis.HORIZONTAL) == 1
    assert divider.flex_for(Axis.VERTICAL) == 0

    VBox(divider).layout(pg.Rect(0, 0, 20, 100))

    assert divider.rect == pg.Rect(0, 0, 20, 2)

    spacer = Spacer()
    HBox(divider, spacer).layout(pg.Rect(0, 0, 20, 100))

    assert divider.rect == pg.Rect(0, 49, 10, 2)
    assert spacer.rect == pg.Rect(10, 0, 10, 100)
