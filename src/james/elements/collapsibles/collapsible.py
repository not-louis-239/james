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


from typing import Literal

import pygame as pg
from pygame import Rect, Surface

from james.helpers.base_elem import Element
from james.helpers.custom_types import SupportsGetItemColour


class Collapsible[K](Element[K]):
    def __init__(
            self, *,
            flex: float = 0, shrink: float = 0,
            trigger: Element, content: Element,
            gap: int = 0,  # gap between trigger and content when expanded
            expand_direction: Literal["up", "down", "left", "right"] = "down",
            hover_tooltip: Element | None = None,
        ) -> None:
        super().__init__(
            flex=flex, shrink=shrink, interactive=True,
            hover_tooltip=hover_tooltip
        )

        self.trigger = trigger
        self.content = content
        self.gap = gap
        self.expand_direction = expand_direction

        self.add_child(trigger)
        self.add_child(content)

        self.expanded = False
        # Toggle only when the release matches a press that began on the trigger.
        self._trigger_pressed = False

    def preferred_size(self) -> tuple[int, int]:
        trigger_w, trigger_h = self.trigger.preferred_size()
        content_w, content_h = self.content.preferred_size()

        if not self.expanded:
            return trigger_w, trigger_h

        if self.expand_direction in ["up", "down"]:
            return (
                max(trigger_w, content_w),
                trigger_h + self.gap + content_h
            )

        return (
            trigger_w + self.gap + content_w,
            max(trigger_h, content_h),
        )

    def layout(self, rect: Rect) -> None:
        self.assign_rect(rect)

        trigger_w, trigger_h = self.trigger.preferred_size()

        # Not expanded
        if not self.expanded:
            self.trigger.layout(rect)
            return

        # Expand vertically
        if self.expand_direction in ("up", "down"):
            available_h = rect.height - trigger_h - self.gap

            if self.expand_direction == "down":
                trigger_rect = Rect(
                    rect.x,
                    rect.y,
                    rect.width,
                    trigger_h,
                )
                content_rect = Rect(
                    rect.x,
                    rect.y + trigger_h + self.gap,
                    rect.width,
                    available_h,
                )

            else:  # up
                content_rect = Rect(
                    rect.x,
                    rect.y,
                    rect.width,
                    available_h,
                )
                trigger_rect = Rect(
                    rect.x,
                    rect.bottom - trigger_h,
                    rect.width,
                    trigger_h,
                )

        # Expand horizontally
        else:
            available_w = rect.width - trigger_w - self.gap

            if self.expand_direction == "right":
                trigger_rect = Rect(
                    rect.x,
                    rect.y,
                    trigger_w,
                    rect.height,
                )
                content_rect = Rect(
                    rect.x + trigger_w + self.gap,
                    rect.y,
                    available_w,
                    rect.height,
                )

            else:  # left
                content_rect = Rect(
                    rect.left,
                    rect.y,
                    available_w,
                    rect.height,
                )
                trigger_rect = Rect(
                    rect.right - trigger_w,
                    rect.y,
                    trigger_w,
                    rect.height,
                )

        self.trigger.layout(trigger_rect)
        self.content.layout(content_rect)

    def toggle(self) -> None:
        self.expanded = not self.expanded
        self.invalidate_layout()

    def handle_event(self, event: pg.Event) -> bool:
        if event.type not in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP):
            return False

        if event.button != 1 or not self.visible or self.disabled:
            return False

        pos = event.pos if hasattr(event, "pos") else pg.mouse.get_pos()
        if event.type == pg.MOUSEBUTTONDOWN:
            self._trigger_pressed = self.trigger.contains_point(
                self.global_to_local(pos)
            )
            return self._trigger_pressed

        trigger_pressed = self._trigger_pressed
        self._trigger_pressed = False
        if trigger_pressed and self.trigger.contains_point(self.global_to_local(pos)):
            self.toggle()
            return True
        return False

    def draw_default(
            self,
            surface: Surface,
            theme: SupportsGetItemColour,
            visible_rect: Rect | None = None,
        ) -> None:
        if not self.visible:
            return

        if self.expanded:
            children = (self.trigger, self.content)
        else:
            children = (self.trigger,)

        for child in children:
            if visible_rect is None or child.rect.colliderect(visible_rect):
                child.draw_default(surface, theme, visible_rect)
