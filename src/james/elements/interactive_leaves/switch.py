from collections.abc import Callable
from typing import Callable

import pygame as pg
from pygame import Rect

from james.helpers.utils import clamp, smoothstep_colours, smoothstep
from james.ctx.render import RenderContext
from james.helpers.base_elem import Element
from james.elements.interactive_leaves.button import _Button


class Switch[K](_Button[K]):
    """A switch whose thumb moves horizontally, from the left when the switch is inactive,
    to the right when the switch is active. The thumb can be pressed to toggle the switch's state."""

    def __init__(
            self, *,
            flex: float = 0,
            shrink: float = 0,
            hover_tooltip: Element | None = None,
            k_bg_colour: K | None = None,
            k_bg_hovered: K | None = None,
            k_bg_pressed: K | None = None,
            k_fg_colour: K,
            k_fg_hovered: K | None = None,
            k_fg_pressed: K | None = None,
            k_bg_activated_colour: K,
            k_bg_activated_hovered: K | None = None,
            k_bg_activated_pressed: K | None = None,
            k_border_colour: K | None = None,
            k_border_hovered: K | None = None,
            k_border_pressed: K | None = None,
            border_w: int = 0,
            activated: bool = False,
            on_updated: Callable[[bool], None] | None = None,
            animation_duration: float = 0.2,
            track_size: tuple[int, int] = (48, 24),
            thumb_radius: int = 8,
        ) -> None:
        super().__init__(
            flex=flex,
            shrink=shrink,
            k_bg_colour=k_bg_colour,
            k_bg_hovered=k_bg_hovered,
            k_bg_pressed=k_bg_pressed,
            k_fg_colour=k_fg_colour,
            k_fg_hovered=k_fg_hovered,
            k_fg_pressed=k_fg_pressed,
            k_border_colour=k_border_colour,
            k_border_hovered=k_border_hovered,
            k_border_pressed=k_border_pressed,
            border_w=border_w,
            hover_tooltip=hover_tooltip,
            on_click=self._toggle
        )

        self.k_bg_activated_colour = k_bg_activated_colour
        self.k_bg_activated_hovered = k_bg_activated_hovered if k_bg_activated_hovered is not None else k_bg_activated_colour
        self.k_bg_activated_pressed = k_bg_activated_pressed if k_bg_activated_pressed is not None else k_bg_activated_colour

        self.activated = activated
        self.on_updated = on_updated

        self.animation_duration = animation_duration
        self.visual_state = 1 if activated else 0

        # XXX: Right now James doesn't support vertical switches.
        # Maybe in a future update I could implement that.
        if track_size[1] > track_size[0]:
            raise ValueError("Vertical tracks not yet supported. Please ensure your track is wider than it is tall.")
        self.track_size = track_size
        self.thumb_radius = thumb_radius

    @property
    def k_bg_activated(self) -> K | None:
        return (
            self.k_bg_activated_pressed if self.pressed or self._armed
            else self.k_bg_activated_hovered if self.hovered
            else self.k_bg_activated_colour
        )

    def _toggle(self) -> None:
        self.activated = not self.activated
        if self.on_updated is not None:
            self.on_updated(self.activated)

    def preferred_size(self) -> tuple[int, int]:
        track_w, track_h = self.track_size
        thumb_d = self.thumb_radius * 2

        straight_w = track_w - track_h

        switch_w = straight_w + max(thumb_d, track_h)
        switch_h = max(track_h, thumb_d)

        return (switch_w, switch_h)

    def update(self, dt_s: float) -> None:
        if self.activated:
            self.visual_state += dt_s / self.animation_duration
        else:
            self.visual_state -= dt_s / self.animation_duration

        self.visual_state = clamp(self.visual_state, 0, 1)

    def draw(self, render_ctx: RenderContext) -> None:
        # Determine colours
        bg_colour = smoothstep_colours(
            render_ctx.theme[self.k_bg],
            render_ctx.theme[self.k_bg_activated],
            self.visual_state
        )

        # Draw track
        cx, cy = self.rect.center
        track_rect = Rect(
            cx - self.track_size[0] / 2,
            cy - self.track_size[1] / 2,
            self.track_size[0],
            self.track_size[1]
        )

        pg.draw.rect(
            render_ctx.out_surface,
            bg_colour,
            track_rect,
            border_radius=self.track_size[1] // 2
        )

        # Draw track border if applicable
        if (border := self.k_border) is not None:
            pg.draw.rect(
                render_ctx.out_surface,
                render_ctx.theme[border],
                track_rect,
                border_radius=self.track_size[1] // 2,
                width=self.border_w
            )

        # Draw thumb
        half_straight = (self.track_size[0] - self.track_size[1]) / 2
        x_left = cx - half_straight
        x_right = cx + half_straight

        x_centre_pos = smoothstep(x_left, x_right, self.visual_state)
        y_centre_pos = cy

        pg.draw.circle(
            render_ctx.out_surface,
            render_ctx.theme[self.k_fg],
            (x_centre_pos, y_centre_pos),
            self.thumb_radius,
        )

        # Draw thumb border if applicable
        if (border := self.k_border) is not None:
            pg.draw.circle(
                render_ctx.out_surface,
                render_ctx.theme[border],
                (x_centre_pos, y_centre_pos),
                self.thumb_radius,
                self.border_w
            )
