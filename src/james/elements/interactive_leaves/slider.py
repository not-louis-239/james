from collections.abc import Callable, Mapping

import pygame as pg

from james.ctx import RenderContext
from james.helpers.base_elem import Element
from james.helpers.enums import Axis, SliderStyle
from james.helpers.utils import clamp, get_text_surf, lerp


_ENDS = (0.0, 1.0)


class Slider[K, T_vg](Element[K]):
    """A UI slider whose knob stays within the slider's bounds.

    At 0% progress, the knob centre is ``knob_size / 2`` pixels from the
    left or top of the groove. At 100%, it is ``knob_size / 2`` pixels from the
    right or bottom of the groove. The knob does not move past those bounds.

    WARNING: Do not put this next to an element that frequently changes size
    in a way that could affect the amount of space available for the `Slider`,
    or you may encounter unpredictable and erratic behavior.
    """

    def __init__(
            self, *,
            flex: float = 1.0,
            shrink: float = 0.0,
            interactive: bool = False,
            hover_tooltip: Element | None = None,
            groove_thickness: int,
            knob_size: int,
            k_groove_base: K,
            k_groove_hovered: K | None = None,
            k_groove_active: K | None = None,
            k_groovefill_base: K | None = None,
            k_groovefill_hovered: K | None = None,
            k_groovefill_active: K | None = None,
            k_knob_base: K,
            k_knob_hovered: K | None = None,
            k_knob_active: K | None = None,
            value_getter: Callable[[float], T_vg],
            on_updated: Callable[[T_vg], None],
            orientation: Axis = Axis.HORIZONTAL,
            style: SliderStyle = SliderStyle.CIRCLE,
            initial_position: float = 0,
            pivot_position: float = 0,
            k_marker: K | None = None,
            marker_positions: list[float] | None = None,
            marker_thickness: int = 2,
            marker_length: int = 5,
            labels: Mapping[float, str] | None = None,
            k_labels: K | None = None,
            label_font: pg.Font | None = None,
            label_offset: tuple[int, int] = (0, 10),
        ) -> None:
        """
        Notes:
            value_getter:
                A function that accepts a float in range of [0..1] and returns
                the semantic value represented by the Slider at the time it is called.
            on_updated:
                A callback that is called whenever the Slider's value changes.
            orientation:
                Refers to the direction along which the knob moves.
            pivot_position:
                Draw a filled bar starting from the pivot position and
                ending at the Slider's active position. Will not take effect
                if `k_groovefill` is set to None or not provided.
            marker_positions:
                List of relative positions to show markers for. If not provided,
                defaults to no markers if the `pivot_position` is 0 or 1,
                or the pivot position as the only marker.
            marker_length:
                The markers extend this many pixels perpendicular to `self`'s
                orientation from the edge of the groove, not from the centre.
            labels:
                Text keyed by relative position along the slider.
            label_font:
                Font used for labels. Required when labels are supplied.
            k_labels:
                Label colour key. Defaults to the knob's base colour.
            label_offset:
                Pixel offset from the groove's bottom edge (horizontal) or
                right edge (vertical). Labels are centred along the groove.
        """

        super().__init__(flex=flex, shrink=shrink, interactive=interactive, hover_tooltip=hover_tooltip)

        self.groove_thickness = groove_thickness
        self.knob_size = knob_size

        self.k_groove_base = k_groove_base
        self.k_groove_hovered = k_groove_hovered if k_groove_hovered is not None else k_groove_base
        self.k_groove_active = k_groove_active if k_groove_active is not None else k_groove_base

        self.k_groovefill_base = k_groovefill_base
        self.k_groovefill_hovered = k_groovefill_hovered if k_groovefill_hovered is not None else k_groovefill_base
        self.k_groovefill_active = k_groovefill_active if k_groovefill_active is not None else k_groovefill_base

        self.k_knob_base = k_knob_base
        self.k_knob_hovered = k_knob_hovered if k_knob_hovered is not None else k_knob_base
        self.k_knob_active = k_knob_active if k_knob_active is not None else k_knob_base

        self.value_getter = value_getter
        self.on_updated = on_updated

        self.orientation = orientation
        self.style = style
        self.pivot_position = pivot_position

        # Marker settings
        self.k_marker = k_marker if k_marker is not None else self.k_groove_base
        self.marker_thickness = marker_thickness
        self.marker_length = marker_length

        if marker_positions is not None:
            self.marker_positions: list[float] = marker_positions
        else:
            # Default: if the pivot position is not at the end, set that
            # as the marker position
            if pivot_position not in _ENDS:
                self.marker_positions = [pivot_position]
            else:
                self.marker_positions = []

        # Label configuration
        self.labels = labels if labels is not None else {}
        if self.labels and label_font is None:
            raise ValueError("label_font is required when labels are supplied")
        self.k_labels = k_labels if k_labels is not None else k_knob_base
        self.label_font = label_font
        self.label_offset = label_offset

        # Set initial state
        self._armed = False
        self._position = initial_position
        self.on_updated(self.value_getter(self._position))

    def set_position(self, new_position: float) -> None:
        if not 0 <= new_position <= 1:
            raise ValueError("Position must be between 0 and 1")

        if new_position == self._position:
            return

        self._position = new_position
        self.on_updated(self.value_getter(new_position))

    def _get_progress_for_pos(self, pos: tuple[int, int]) -> float:
        """Map a pointer position to the knob's bounded progress range."""

        if self.orientation == Axis.HORIZONTAL:
            start = self.rect.left + self.knob_size / 2
            end = self.rect.right - self.knob_size / 2
            pointer = pos[0]
        else:
            start = self.rect.top + self.knob_size / 2
            end = self.rect.bottom - self.knob_size / 2
            pointer = pos[1]

        if end <= start:
            return 0.0

        progress = clamp((pointer - start) / (end - start), 0.0, 1.0)
        return progress

    @property
    def current_position(self) -> float:
        """
        Returns the state of the slider from 0 to 1, where:
          - 0 is the left or top position
          - 1 is the right or bottom position
        """

        return self._position

    @property
    def get_current_value(self) -> T_vg:
        pos = self.current_position
        return self.value_getter(pos)

    @property
    def k_groove(self) -> K:
        return (
            self.k_groove_active if self.pressed or self._armed
            else self.k_groove_hovered if self.hovered
            else self.k_groove_base
        )

    @property
    def k_groovefill(self) -> K | None:
        return (
            self.k_groovefill_active if self.pressed or self._armed
            else self.k_groovefill_hovered if self.hovered
            else self.k_groovefill_base
        )

    @property
    def k_knob(self) -> K:
        return (
            self.k_knob_active if self.pressed or self._armed
            else self.k_knob_hovered if self.hovered
            else self.k_knob_base
        )

    def handle_event(self, event: pg.Event) -> bool:
        if not self.visible or self.disabled:
            self._armed = False
            return False

        if event.type == pg.MOUSEBUTTONDOWN:
            if event.button != 1:
                return False
            pos = event.pos if hasattr(event, "pos") else pg.mouse.get_pos()
            if self.parent is not None:
                pos = self.parent.global_to_local(pos)
            if not self.rect.collidepoint(pos):
                return False
            self._armed = True
        elif event.type == pg.MOUSEMOTION:
            if not self._armed:
                return False
            pos = event.pos if hasattr(event, "pos") else pg.mouse.get_pos()
            if self.parent is not None:
                pos = self.parent.global_to_local(pos)
        elif event.type == pg.MOUSEBUTTONUP and event.button == 1:
            if not self._armed:
                return False
            self._armed = False
            # The last press or motion event already established the value.
            # Release only ends the drag; its position may differ slightly
            # from the last motion event and must not cause a final snap.
            return True
        else:
            return False

        self.set_position(self._get_progress_for_pos(pos))
        return True

    def hit_test(self, pos: tuple[int, int]) -> Element | None:
        """Sliders are pointer targets even though they are not containers."""
        if not self.visible or not self.contains_point(pos):
            return None
        return self

    def preferred_size(self) -> tuple[int, int]:
        if self.orientation == Axis.HORIZONTAL:
            preferred_width = self.knob_size
            preferred_height = max(self.groove_thickness, self.knob_size)
        else:
            preferred_height = self.knob_size
            preferred_width = max(self.groove_thickness, self.knob_size)

        label_space = self._label_space()
        if self.orientation == Axis.HORIZONTAL:
            preferred_height += label_space
        else:
            preferred_width += label_space
        return preferred_width, preferred_height

    def _label_space(self) -> int:
        """Cross-axis space needed beyond the groove for labels."""
        if not self.labels or self.label_font is None:
            return 0
        if self.orientation == Axis.HORIZONTAL:
            return max(0, self.label_offset[1]) + self.label_font.get_height()
        return max(0, self.label_offset[0]) + max(
            self.label_font.size(label)[0] for label in self.labels.values()
        )

    def _get_groove_rect(self) -> pg.Rect:
        """Get the full rect of the `Slider`'s groove. Returns a `pygame.Rect`."""

        if self.orientation == Axis.HORIZONTAL:
            groove_w = self.rect.width - (self.groove_thickness if self.style == SliderStyle.CIRCLE else 0)
            groove_h = self.groove_thickness
        else:
            groove_w = self.groove_thickness
            groove_h = self.rect.height - (self.groove_thickness if self.style == SliderStyle.CIRCLE else 0)

        label_space = self._label_space()
        groove_left = self.rect.center[0] - groove_w / 2
        groove_top = self.rect.center[1] - groove_h / 2
        if self.orientation == Axis.HORIZONTAL:
            groove_top -= label_space / 2
        else:
            groove_left -= label_space / 2

        return pg.Rect(groove_left, groove_top, groove_w, groove_h)

    def _get_groovefill_rect(self) -> pg.Rect:
        """Get what is supposed to be the filled part of the
        `Slider`'s groove. Returns a `pygame.Rect`."""

        left, top, w, h = self._get_groove_rect()

        # This exploits Pygame 2.0+'s behaviour of normalising
        # rects with negative width or height to extend leftwards or upwards.
        return pg.Rect(
            (
                left,
                top + h * self.pivot_position,
                w,
                h * (self._position - self.pivot_position),
            )
            if self.orientation == Axis.VERTICAL else
            (
                left + w * self.pivot_position,
                top,
                w * (self._position - self.pivot_position),
                h,
            )
        )

    def get_centre_position(self, pos: float) -> float:
        """Return the x-position, if `self.orientation == Axis.HORIZONTAL`,
        or the y-position,  if `self.orientation == Axis.VERTICAL` at a
        certain `pos` on the groove, in `[0..1]`."""

        if self.orientation == Axis.HORIZONTAL:
            centre_position = lerp(
                self.rect.left + self.knob_size / 2,
                self.rect.right - self.knob_size / 2,
                pos,
            )
        else:
            centre_position = lerp(
                self.rect.top + self.knob_size / 2,
                self.rect.bottom - self.knob_size / 2,
                pos,
            )

        return centre_position

    def get_marker_line_positions(self) -> tuple[tuple[tuple[float, float], tuple[float, float]], ...]:
        if not self.marker_positions:
            return ()

        positions: list[tuple[tuple[float, float], tuple[float, float]]] = []
        groove_rect = self._get_groove_rect()

        for pos in self.marker_positions:
            centre_position = self.get_centre_position(pos)
            if self.orientation == Axis.HORIZONTAL:
                positions.append((
                    (centre_position, groove_rect.top - self.marker_length),
                    (centre_position, groove_rect.bottom + self.marker_length),
                ))
            else:
                positions.append((
                    (groove_rect.left - self.marker_length, centre_position),
                    (groove_rect.right + self.marker_length, centre_position),
                ))

        return tuple(positions)

    def draw_primitive(self, render_ctx: RenderContext) -> None:
        groove_rect = self._get_groove_rect()
        groove_w, groove_h = groove_rect[2], groove_rect[3]

        if self.orientation == Axis.HORIZONTAL:
            start = self.rect.left + self.knob_size / 2
            end = self.rect.right - self.knob_size / 2
            knob_centre = lerp(start, end, self._position), groove_rect.centery
        else:
            start = self.rect.top + self.knob_size / 2
            end = self.rect.bottom - self.knob_size / 2
            knob_centre = groove_rect.centerx, lerp(start, end, self._position)

        # Draw markers
        for start, end in self.get_marker_line_positions():
            pg.draw.line(
                render_ctx.out_surface,
                render_ctx.theme[self.k_marker],
                (start[0], start[1]),
                (end[0], end[1]),
                self.marker_thickness,
            )

        if self.style == SliderStyle.CIRCLE:
            # Draw groove
            pg.draw.rect(
                render_ctx.out_surface,
                render_ctx.theme[self.k_groove],
                groove_rect,
                border_radius=min(groove_w, groove_h) // 2
            )

            # Draw groove fill
            if self.k_groovefill is not None:
                pg.draw.rect(
                    render_ctx.out_surface,
                    render_ctx.theme[self.k_groovefill],
                    self._get_groovefill_rect(),
                    border_radius=min(groove_w, groove_h) // 2
                )

            # Draw knob
            pg.draw.circle(render_ctx.out_surface, render_ctx.theme[self.k_knob], knob_centre, self.knob_size / 2)

        else:
            # Draw groove
            pg.draw.rect(
                render_ctx.out_surface,
                render_ctx.theme[self.k_groove],
                groove_rect
            )

            # Draw groove fill
            if self.k_groovefill is not None:
                pg.draw.rect(
                    render_ctx.out_surface,
                    render_ctx.theme[self.k_groovefill],
                    self._get_groovefill_rect(),
                )

            # Draw knob
            pg.draw.rect(
                render_ctx.out_surface,
                render_ctx.theme[self.k_knob],
                (
                    knob_centre[0] - self.knob_size / 2,
                    knob_centre[1] - self.knob_size / 2,
                    self.knob_size,
                    self.knob_size,
                )
            )

        # Draw labels after the groove and knob.
        if self.label_font is not None:
            for value, label in self.labels.items():
                text = get_text_surf(self.label_font, label, render_ctx.theme[self.k_labels])
                position = self.get_centre_position(value)
                dx, dy = self.label_offset
                if self.orientation == Axis.HORIZONTAL:
                    rect = text.get_rect(midtop=(round(position + dx), groove_rect.bottom + dy))
                    rect.x = max(self.rect.left, min(rect.x, self.rect.right - rect.width))
                else:
                    rect = text.get_rect(midleft=(groove_rect.right + dx, round(position + dy)))
                    rect.y = max(self.rect.top, min(rect.y, self.rect.bottom - rect.height))
                render_ctx.out_surface.blit(text, rect)

    def draw(self, render_ctx: RenderContext) -> None:
        if not self.visible or not render_ctx.clip_rect.colliderect(self.rect):
            return

        self.draw_primitive(render_ctx)
