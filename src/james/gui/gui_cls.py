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


from dataclasses import dataclass

import pygame as pg

from james._internals.constants import (
    DUMMY_SURFACE,
    HOVER_TOOLTIP_MARGIN,
    MAX_UPDATES_PER_FRAME,
)
from james.ctx import RenderContext
from james.helpers.base_elem import Element
from james.helpers.custom_types import SupportsGetItemColour

# This is an alias for clarity.
# By default, an element's tooltip is `None`, which shows no tooltip,
# but if it is nested inside an element that has one, shows that element's tooltip
# instead.
# With `NO_TOOLTIP` an element suppresses any tooltips provided by its parents.
NO_TOOLTIP = False


@dataclass(kw_only=True)
class JamesContext:
    """Context for rendering James GUI elements. Sets default behaviour
    for ``GUI`` instances. Do not confuse this with ``RenderContext``,
    which describes rendering parameters for individual elements."""

    window: pg.Window | None = None
    dpi_ratio: float | None = None
    highdpi: bool = False

    @property
    def drawable_size(self) -> tuple[int, int] | None:
        if self.window is None:
            return None

        if not self.highdpi:
            return self.window.size

        if self.dpi_ratio is None:
            raise ValueError("DPI ratio is not set. Set it using `set_context_parameters`.")

        wn_size = self.window.size

        return (
            int(wn_size[0] * self.dpi_ratio),
            int(wn_size[1] * self.dpi_ratio),
        )


_jctx = JamesContext()

def set_context_parameters(*, window: pg.Window | None = None, dpi_ratio: float | None = None, highdpi: bool = False) -> None:
    """Set the global context that ``GUI``s use for rendering.
    It is recommended to run this function at the beginning of your program
    if you need to set a window, set DPI, set internal rendering size, etc.
    and also every time your window size changes."""
    _jctx.window = window
    _jctx.dpi_ratio = dpi_ratio
    _jctx.highdpi = highdpi


def _propagate_update(elem: Element, dt_s: float) -> None:
    """Call `elem.update(dt_s)` and spread the update call recursively
    to all of `elem`'s descendants."""

    elem.update(dt_s)
    for c in elem.children:
        _propagate_update(c, dt_s)


def _get_tooltip(hovered_elem: Element) -> Element | None:
    """Get the tooltip that should be shown, given the user
    is currently hovered over `hovered_elem`.
    If no tooltip should be shown, return `None`."""

    current = hovered_elem

    while current is not None:
        if current.hover_tooltip is NO_TOOLTIP:
            return None

        if current.hover_tooltip is not None:
            return current.hover_tooltip

        current = current.parent

    return None


class GUI:
    def __init__(
            self,
            *layers: Element,
            hover_tooltip_margin: int = HOVER_TOOLTIP_MARGIN,
            tps: float = 60.0,
            ctx: JamesContext | None = None,
            auto_clip: bool = True,
            use_work_surface: bool = True,
        ):
        """Create a graphical user interface for managing updates, drawing and input.
        Each layer in `layers` is treated as its own separate root element.
        `tps` (ticks per second) controls how many updates to perform per second.

        Optionally includes a context. With no context specified, a ``GUI``
        will use the default global context.

        If `use_work_surface` is disabled, then auto-clip is irrelevant as the ``GUI``
        will attempt to draw the GUI to the output surface directly. This may improve
        performance by avoiding a blit, but may cause visual artefacts for alpha
        elements. This only disables the work surface for the main UI, a separate
        work surface will still be used for tooltips as James expects that these
        are usually small and thus relatively cheap to render and blit."""

        if tps <= 0:
            raise ValueError("tps must be greater than 0")

        self.tps = tps

        self.jctx = ctx if ctx is not None else _jctx

        if self.jctx.highdpi:
            if self.jctx.window is None:
                raise ValueError("High-DPI contexts require a window.")
            if self.jctx.dpi_ratio is None:
                raise ValueError("High-DPI contexts require a valid DPI ratio.")

        self.layers = list(layers)

        self.hovered: Element | None = None
        self.pressed: Element | None = None

        # Keyboard input follows the most recently clicked focusable element.
        self.focused: Element | None = None

        # Keep motion and release events on the element that received the press.
        self._pointer_capture: Element | None = None

        # Use a time accumulator for fixed timestep behaviour
        self._time_accum = 0.0

        self.tooltip_margin = hover_tooltip_margin

        # The main work surface for drawing the GUI
        self._work_surface: pg.Surface = DUMMY_SURFACE

        # Tooltip work surface for drawing the tooltips
        # so we don't have to juggle one surface for both the GUI and tooltips.
        self._tooltip_work_surface: pg.Surface = DUMMY_SURFACE

        # This prevents a lot of wasteful James invocations
        # that draw mostly empty space.
        self.auto_clip = auto_clip
        self.clip_rect: pg.Rect | None = None
        self.use_work_surface = use_work_surface

    def invalidate_clip_rect(self) -> None:
        """Tell the GUI that the clip rect needs re-evaluating.
        Do this manually when the size of your root changes."""
        self.clip_rect = None

    def _surface_pos(self, pos: tuple[int, int]) -> tuple[int, int]:
        """Map window-space pointer coordinates to display-surface pixels."""
        if not self.jctx.highdpi:
            return pos

        assert self.jctx.window is not None
        window_w, window_h = self.jctx.window.size

        assert self.jctx.drawable_size is not None
        surface_w, surface_h = self.jctx.drawable_size
        return (
            round(pos[0] * surface_w / window_w),
            round(pos[1] * surface_h / window_h),
        )

    @property
    def tick_duration(self) -> float:
       """The duration of a single tick in seconds."""
       return 1 / self.tps

    def _prepare_work_surface(self, dims: tuple[int, int]) -> None:
        """Clear work surface and refresh dimensions if they are incorrect."""

        if self._work_surface.size != dims:
            self._work_surface = pg.Surface(dims, pg.SRCALPHA)
        self._work_surface.fill((0, 0, 0, 0))

    def _prepare_tooltip_work_surface(self, dims: tuple[int, int]) -> None:
        """Clear tooltip work surface and refresh dimensions if they are incorrect."""

        if self._tooltip_work_surface.size != dims:
            self._tooltip_work_surface = pg.Surface(dims, pg.SRCALPHA)
        self._tooltip_work_surface.fill((0, 0, 0, 0))

    def _dispatch_to_target(self, target: Element, event: pg.Event) -> bool:
        """Attempt to dispatch an event to the target element.
        If the initial dispatch fails, keep walking up `target`'s ancestors
        until it reaches the root element or the event is consumed.

        Returns `True` if the event was eventually consumed, or `False`
        if it wasn't."""

        current: Element | None = target

        while current is not None:
            if current.handle_event(event):
                return True
            current = current.parent

        return False

    def _dispatch_pointer_event(
            self, event: pg.Event, pos: tuple[int, int]
        ) -> tuple[bool, Element | None]:
        """Dispatch a pointer event to the target element.

        Returns:
            consumed (bool):
                Whether an element handled the event.

            target (Element | None):
                The original hit-tested element, or None if no element
                consumed the event.
        """

        for root in self.layers[::-1]:
            if (target := root.hit_test(pos)) is None:
                continue

            if self._dispatch_to_target(target, event):
                # (True, target) - The event was consumed, but return `target`
                # still because that is where the dispatch started.
                return True, target

        # (False, None) - no element handled the event, and it was not consumed.
        return False, None

    @staticmethod
    def _get_focusable(target: Element | None) -> Element | None:
        """Walk up the `target` `Element`'s parent hierarchy and
        return the first element that is focusable.
        If no such element can be found, return `None`."""

        current = target
        while current is not None:
            if current.focusable:
                return current
            current = current.parent
        return None

    def handle_event(self, event: pg.Event) -> bool:
        """
        Handle a `pygame` event and return `True` if the event was
        consumed, otherwise return `False`.
          - Redirects pointer events to the topmost element that
            was hit, or lets the event fall through if no element
            accepts it.
          - Redirects keyboard events to the currently focused
            element.
        """

        pointer_events = (
            pg.MOUSEBUTTONDOWN,
            pg.MOUSEBUTTONUP,
            pg.MOUSEMOTION,
            pg.MOUSEWHEEL,
        )

        if event.type in pointer_events:
            # Prefer the event's position so queued events use their own coordinates.
            pos = event.pos if hasattr(event, "pos") else pg.mouse.get_pos()
            if self.jctx.highdpi:
                pos = self._surface_pos(pos)
                event = pg.event.Event(event.type, {**event.dict, "pos": pos})

            if event.type == pg.MOUSEBUTTONDOWN:
                previous_focus = self.focused
                consumed, target = self._dispatch_pointer_event(event, pos)
                next_focus = self._get_focusable(target) if consumed else None
                blurred = False
                # Only a consumed click on another focusable element changes focus.
                if (
                    next_focus is not None
                    and previous_focus is not None
                    and previous_focus is not next_focus
                ):
                    blurred = previous_focus.handle_event(event)

                if next_focus is not None:
                    self.focused = next_focus

                self._pointer_capture = target if consumed else None
                return consumed or blurred

            if event.type == pg.MOUSEBUTTONUP:
                captured = self._pointer_capture
                self._pointer_capture = None
                if captured is not None:
                    return self._dispatch_to_target(captured, event)

            if event.type == pg.MOUSEMOTION and self._pointer_capture is not None:
                return self._dispatch_to_target(self._pointer_capture, event)

            consumed, _ = self._dispatch_pointer_event(event, pos)
            return consumed

        if event.type in (pg.KEYDOWN, pg.KEYUP, pg.TEXTINPUT, pg.TEXTEDITING) and self.focused is not None:
            return self._dispatch_to_target(self.focused, event)

        return False

    def hit_test(self, pos: tuple[int, int]) -> Element | None:
        """Returns the element under the given position,
        that is willing to accept a user input at `pos`,
        or None if no such element is found."""

        for root in self.layers[::-1]:
            if (hit := root.hit_test(pos)) is not None:
                return hit

        return None

    def _run_tick(self, dt_s: float) -> None:
        """Run a single fixed-timestep tick on the GUI."""

        new_hovered = self.hit_test(self._surface_pos(pg.mouse.get_pos()))

        for layer in self.layers:
            _propagate_update(layer, dt_s)

        if pg.mouse.get_pressed()[0]:
            new_pressed = new_hovered
        else:
            new_pressed = None

        if new_hovered is not self.hovered:
            if self.hovered is not None:
                self.hovered.hovered = False

            if new_hovered is not None:
                new_hovered.hovered = True

            self.hovered = new_hovered

        if new_pressed is not self.pressed:
            if self.pressed is not None:
                self.pressed.pressed = False

            if new_pressed is not None:
                new_pressed.pressed = True

            self.pressed = new_pressed

    def update(self, dt_s: float) -> None:
        """"Convert variable `dt_s` to fixed timesteps and run them
        on the GUI. Call this once per game loop iteration."""

        self._time_accum += dt_s
        tick_duration = self.tick_duration
        ticks: int = 0

        while self._time_accum >= tick_duration and ticks < MAX_UPDATES_PER_FRAME:
            self._time_accum -= tick_duration
            self._run_tick(dt_s=tick_duration)
            ticks += 1

    def layout(self, rects: list[pg.Rect | None] | pg.Rect) -> None:
        """Lay out layers according to `rects`.
        The number of rects must be equal to the number of layers.
        Use `None` as an entry in rects to leave a layer unchanged.

        `layout()` allows passing in a singular `pg.Rect` to use
        for laying out ALL layers in the GUI."""

        if not isinstance(rects, list):
            for root in self.layers:
                root.layout(rects)
            return

        if len(rects) != len(self.layers):
            raise ValueError("The number of layout rects must match the number of layers")

        for root, rect in zip(self.layers, rects):
            if rect is not None:
                root.layout(rect)

    def draw(self, surface: pg.Surface, theme: SupportsGetItemColour) -> None:
        if self.use_work_surface:
            ctx = RenderContext(
                out_surface=self._work_surface,
                theme=theme,
                clip_rect=self.clip_rect if self.clip_rect is not None else self._work_surface.get_rect()
            )

            # Draw each root to the surface.
            clip_rects: list[pg.Rect] = []

            for root in self.layers:
                self._prepare_work_surface(surface.size)

                root.draw(ctx)
                if self.clip_rect is None and self.auto_clip:
                    clip_rects.append(self._work_surface.get_bounding_rect())

                surface.blit(
                    self._work_surface,
                    self.clip_rect.topleft if self.clip_rect is not None else (0, 0),
                    self.clip_rect
                )

            if self.clip_rect is None and self.auto_clip:
                clip = clip_rects[0].unionall(clip_rects[1:]) if clip_rects else pg.Rect()

                # HACK: We check to see if it's not an empty rect
                # because sometimes there can be bugs that cause the rect to be empty.
                # It's probably not the best fix for now but whatever, it works.
                if clip != pg.Rect(0, 0, 0, 0):
                    self.clip_rect = clip
            elif not self.auto_clip:
                self.clip_rect = surface.get_rect()
        else:
            ctx = RenderContext(
                out_surface=surface,
                theme=theme,
                clip_rect=surface.get_rect()
            )

            for root in self.layers:
                root.draw(ctx)

        # Draw the hover tooltip.
        if self.hovered and self.hovered is not None:
            # Calculate label position
            # Prefer bottom-right, but if there isn't enough space,
            # switch between bottom<->top or right<->left.

            mx, my = self._surface_pos(pg.mouse.get_pos())
            tooltip = _get_tooltip(self.hovered)
            if not tooltip:
                return  # no tooltip to show

            tw, th = tooltip.preferred_size()
            tooltip_rect = pg.Rect(mx + self.tooltip_margin, my + self.tooltip_margin, tw, th)

            if tooltip.layout_dirty:
                tooltip.layout(tooltip_rect)

            if tooltip_rect.right > surface.get_width():
                tooltip_rect.left = mx - tooltip_rect.width - self.tooltip_margin
                tooltip_rect.right = mx - self.tooltip_margin
            if tooltip_rect.bottom > surface.get_height():
                tooltip_rect.top = my - tooltip_rect.height - self.tooltip_margin
                tooltip_rect.bottom = my - self.tooltip_margin

            tooltip_ctx = RenderContext(
                out_surface=self._tooltip_work_surface,
                theme=theme,
                clip_rect=tooltip_rect,
            )

            # Draw label
            tooltip.layout(tooltip_rect)
            self._prepare_tooltip_work_surface(surface.size)
            tooltip.draw(tooltip_ctx)
            surface.blit(self._tooltip_work_surface, tooltip_rect.topleft, tooltip_rect)
