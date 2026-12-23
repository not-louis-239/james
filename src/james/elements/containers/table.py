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



from collections.abc import Sequence

import pygame as pg

from james._internals.constants import (
    HITBOX_COLOUR_0,
    HITBOX_COLOUR_1,
    HITBOX_W,
)
from james.ctx import RenderContext
from james.helpers.base_elem import Element
from james.helpers.enums import Axis


class Cell:
    def __init__(self, elem: Element, *, colspan: int = 1) -> None:
        """
        Args:
            elem (Element):
                The element to be displayed in the cell.
            colspan (int | None):
                The number of columns the cell should span.
                    - `1` -> one column (the default).
                    - `>1` -> the cell spans multiple columns.
                    - `-1` -> the cell spans the remaining columns.
                      Only one cell per row can have a colspan of -1.
        """
        if colspan == 0 or colspan < -1:
            raise ValueError("colspan must be 1 or greater, or -1")

        self.elem = elem
        self.colspan = colspan


type TableCellContents = Element | Cell


class Table[K](Element[K]):
    def __init__(
            self,
            rows: list[Sequence[TableCellContents]],
            *,
            flex: float = 0,
            shrink: float = 0,
            interactive: bool = False,
            hover_tooltip: Element | None = None,
            row_gap: int = 0,
            column_gap: int = 0,
        ) -> None:
        super().__init__(flex=flex, shrink=shrink, interactive=interactive, hover_tooltip=hover_tooltip)

        self.rows: list[list[Cell]] = []
        self.row_gap = row_gap
        self.column_gap = column_gap

        # Normalise everything to cells
        for row in rows:
            cells: list[Cell] = []
            flex_cell_found = False

            for cell in row:
                cell_obj = cell if isinstance(cell, Cell) else Cell(elem=cell)

                if cell_obj.colspan == -1:
                    if flex_cell_found:
                        raise ValueError("Only one cell can have a flexible colspan")
                    flex_cell_found = True

                cells.append(cell_obj)
                self.add_child(cell_obj.elem)

            self.rows.append(cells)

    def _get_column_count(self) -> int:
        """Determine the number of columns, excluding rows
        containing cells with flexible colspans."""
        return max(
            (
                sum(cell.colspan for cell in row if cell.colspan > 0)
                for row in self.rows
            ),
            default=0,
        )

    def _get_resolved_rows(self) -> list[list[tuple[Cell, int]]]:
        """Resolve flexible colspans into actual column counts.

        Returns:
            list[list[tuple[Cell, int]]]
                The grid of cells and their respective colspans."""

        num_columns = self._get_column_count()
        resolved_rows = []

        for row in self.rows:
            resolved = []
            occupied = 0

            for cell in row:
                colspan = cell.colspan

                if colspan == -1:
                    colspan = num_columns - occupied

                    if colspan <= 0:
                        raise ValueError(
                            "Flexible colspan has no remaining columns"
                        )

                if occupied + colspan > num_columns:
                    raise ValueError(
                        "Row contains more columns than the table"
                    )

                resolved.append((cell, colspan))
                occupied += colspan

            resolved_rows.append(resolved)

        return resolved_rows

    def _get_column_widths(
            self,
            resolved_rows: list[list[tuple[Cell, int]]],
        ) -> list[int]:
        """Calculate preferred column widths."""

        num_columns = self._get_column_count()
        widths = [0] * num_columns

        # First, measure cells occupying exactly one column.
        for row in resolved_rows:
            column = 0

            for cell, colspan in row:
                if colspan == 1:
                    width, _ = cell.elem.preferred_size()
                    widths[column] = max(widths[column], width)

                column += colspan

        # Then accommodate cells spanning multiple columns.
        for row in resolved_rows:
            column = 0

            for cell, colspan in row:
                if colspan > 1:
                    width, _ = cell.elem.preferred_size()

                    available = (
                        sum(widths[column:column + colspan])
                        + self.column_gap * (colspan - 1)
                    )

                    deficit = max(0, width - available)

                    if deficit:
                        # Distribute the additional width evenly.
                        quotient, remainder = divmod(deficit, colspan)

                        for i in range(colspan):
                            widths[column + i] += quotient + (i < remainder)

                column += colspan

        return widths

    def preferred_size(self) -> tuple[int, int]:
        if not self.rows:
            return 0, 0

        resolved_rows = self._get_resolved_rows()
        column_widths = self._get_column_widths(resolved_rows)

        row_heights = [
            max(
                (cell.elem.preferred_size()[1] for cell, _ in row),
                default=0,
            )
            for row in resolved_rows
        ]

        width = sum(column_widths) + max(0, len(column_widths) - 1) * self.column_gap
        height = sum(row_heights) + max(0, len(row_heights) - 1) * self.row_gap

        return width, height


    def layout(self, rect: pg.Rect) -> None:
        self.assign_rect(rect)

        if not self.rows:
            return

        resolved_rows = self._get_resolved_rows()
        column_widths = self._get_column_widths(resolved_rows)

        row_heights = [
            max(
                (cell.elem.preferred_size()[1] for cell, _ in row),
                default=0,
            )
            for row in resolved_rows
        ]

        # Calculate column flex weights.
        column_flexes = [0.0] * len(column_widths)

        for row in resolved_rows:
            column = 0

            for cell, colspan in row:
                if colspan == 1:
                    column_flexes[column] = max(
                        column_flexes[column],
                        cell.elem.flex_for(Axis.HORIZONTAL),
                    )

                column += colspan

        # Calculate row flex weights.
        row_flexes = [
            max(
                (
                    cell.elem.flex_for(Axis.VERTICAL)
                    for cell, _ in row
                ),
                default=0.0,
            )
            for row in resolved_rows
        ]

        # Distribute surplus horizontal space.
        available_width = rect.width - self.column_gap * (len(column_widths) - 1)
        surplus_width = max(0, available_width - sum(column_widths))
        total_column_flex = sum(column_flexes)

        if total_column_flex:
            remaining = surplus_width

            for i, flex in enumerate(column_flexes):
                extra = round(surplus_width * flex / total_column_flex)
                column_widths[i] += extra
                remaining -= extra

            # Correct rounding discrepancies.
            if remaining:
                column_widths[-1] += remaining

        # Distribute surplus vertical space.
        available_height = rect.height - self.row_gap * (len(row_heights) - 1)
        surplus_height = max(0, available_height - sum(row_heights))
        total_row_flex = sum(row_flexes)

        if total_row_flex:
            remaining = surplus_height

            for i, flex in enumerate(row_flexes):
                extra = round(surplus_height * flex / total_row_flex)
                row_heights[i] += extra
                remaining -= extra

            row_heights[-1] += remaining

        # Position cells.
        y = rect.y

        for row, row_height in zip(resolved_rows, row_heights):
            x = rect.x
            column = 0

            for cell, colspan in row:
                width = (
                    sum(column_widths[column:column + colspan])
                    + self.column_gap * (colspan - 1)
                )

                cell.elem.layout(pg.Rect(x, y, width, row_height))

                x += width + self.column_gap
                column += colspan

            y += row_height + self.row_gap

    def draw_hitbox(self, surface: pg.Surface) -> None:
        pg.draw.rect(surface, HITBOX_COLOUR_0, self.rect, HITBOX_W)

        for row in self.rows:
            for cell in row:
                pg.draw.rect(
                    surface,
                    HITBOX_COLOUR_1,
                    cell.elem.rect,
                    HITBOX_W,
                )

    def draw(self, render_ctx: RenderContext) -> None:
        for row in self.rows:
            for cell in row:
                cell.elem.draw(render_ctx)
