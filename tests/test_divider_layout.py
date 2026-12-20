import unittest

import pygame as pg

from james.elements.containers.alignment_boxes import HBox, VBox
from james.elements.static_leaves.divider import Divider
from james.elements.static_leaves.spacer import Spacer
from james.helpers.enums import Axis


class DividerLayoutTests(unittest.TestCase):
    def test_horizontal_divider_flexes_only_horizontally(self) -> None:
        divider = Divider(k_fg="fg", orientation=Axis.HORIZONTAL)

        self.assertEqual(divider.flex_for(Axis.HORIZONTAL), 1)
        self.assertEqual(divider.flex_for(Axis.VERTICAL), 0)

        HBox(divider).layout(pg.Rect(0, 0, 100, 20))

        self.assertEqual(divider.rect, pg.Rect(0, 9, 100, 2))

        spacer = Spacer()
        VBox(divider, spacer).layout(pg.Rect(0, 0, 100, 20))

        self.assertEqual(divider.rect, pg.Rect(0, 0, 100, 2))
        self.assertEqual(spacer.rect.height, 18)

    def test_vertical_divider_flexes_only_vertically(self) -> None:
        divider = Divider(k_fg="fg", orientation=Axis.VERTICAL)

        self.assertEqual(divider.flex_for(Axis.HORIZONTAL), 0)
        self.assertEqual(divider.flex_for(Axis.VERTICAL), 1)

        VBox(divider).layout(pg.Rect(0, 0, 20, 100))

        self.assertEqual(divider.rect, pg.Rect(9, 0, 2, 100))

        spacer = Spacer()
        HBox(divider, spacer).layout(pg.Rect(0, 0, 20, 100))

        self.assertEqual(divider.rect, pg.Rect(0, 0, 2, 100))
        self.assertEqual(spacer.rect.width, 18)


if __name__ == "__main__":
    unittest.main()
