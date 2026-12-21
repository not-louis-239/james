from collections.abc import Callable

import pygame as pg

from james.ctx import RenderContext
from james.helpers.base_elem import Element
from james.helpers.enums import Axis, SliderStyle
from james.helpers.utils import clamp, lerp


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
            k_knob_base: K,
            k_knob_hovered: K | None = None,
            k_knob_active: K | None = None,
            value_getter: Callable[[float], T_vg],
            on_updated: Callable[[T_vg], None],
            orientation: Axis = Axis.HORIZONTAL,
            style: SliderStyle = SliderStyle.CIRCLE,
            initial_position: float = 0,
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
        """

        self.groove_thickness = groove_thickness
        self.knob_size = knob_size

        self.k_groove_base = k_groove_base
        self.k_groove_hovered = k_groove_hovered if k_groove_hovered is not None else k_groove_base
        self.k_groove_active = k_groove_active if k_groove_active is not None else k_groove_base

        self.k_knob_base = k_knob_base
        self.k_knob_hovered = k_knob_hovered if k_knob_hovered is not None else k_knob_base
        self.k_knob_active = k_knob_active if k_knob_active is not None else k_knob_base

        self.value_getter = value_getter
        self.on_updated = on_updated

        self.orientation = orientation
        self.style = style

        # Set initial state
        self._armed = False
        self._position = initial_position
        self.on_updated(self.value_getter(self._position))

        super().__init__(flex=flex, shrink=shrink, interactive=interactive, hover_tooltip=hover_tooltip)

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
            preferred_height = max(self.groove_thickness, self.knob_size)
            preferred_width = self.knob_size
        else:
            preferred_height = self.knob_size
            preferred_width = max(self.groove_thickness, self.knob_size)

        return preferred_height, preferred_width

    def draw_default(self, render_ctx: RenderContext) -> None:
        if not self.visible or not render_ctx.clip_rect.colliderect(self.rect):
            return

        centre = self.rect.center

        if self.orientation == Axis.HORIZONTAL:
            groove_w = self.rect.width
            groove_h = self.groove_thickness
        else:
            groove_w = self.groove_thickness
            groove_h = self.rect.height

        groove_rect = pg.Rect(centre[0] - groove_w / 2, centre[1] - groove_h / 2, groove_w, groove_h)

        if self.orientation == Axis.HORIZONTAL:
            start = self.rect.left + self.knob_size / 2
            end = self.rect.right - self.knob_size / 2
            knob_centre = lerp(start, end, self._position), groove_rect.centery
        else:
            start = self.rect.top + self.knob_size / 2
            end = self.rect.bottom - self.knob_size / 2
            knob_centre = groove_rect.centerx, lerp(start, end, self._position)

        if self.style == SliderStyle.CIRCLE:
            # Draw groove
            pg.draw.rect(render_ctx.out_surface, render_ctx.theme[self.k_groove], groove_rect, border_radius=min(groove_w, groove_h) // 2)

            # Draw knob
            pg.draw.circle(render_ctx.out_surface, render_ctx.theme[self.k_knob], knob_centre, self.knob_size / 2)

        else:
            # Draw groove
            pg.draw.rect(render_ctx.out_surface, render_ctx.theme[self.k_groove], groove_rect)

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
