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

"""
James - 'Just A Modular Element Structure'

UI library for pygame, designed to be modular and easy to use, with NO RECTS in your constructors.
"""

from james.ctx import RenderContext
from james.elements.collapsibles.collapsible import Collapsible
from james.elements.containers.alignment_boxes import HBox, SBox, VBox
from james.elements.containers.group import Group
from james.elements.containers.panel import Panel
from james.elements.containers.scrollable_display import ScrollableDisplay
from james.elements.containers.table import Cell, Table
from james.elements.interactive_leaves.button import Button, CircleButton, RectButton
from james.elements.interactive_leaves.input_box import (
    InputBox,
    set_cursor_flash_interval,
)
from james.elements.interactive_leaves.press_and_hold_button import PressAndHoldButton
from james.elements.interactive_leaves.scrollbar import Scrollbar
from james.elements.interactive_leaves.slider import Slider
from james.elements.interactive_leaves.switch import Switch
from james.elements.static_leaves.divider import Divider
from james.elements.static_leaves.label import Label
from james.elements.static_leaves.spacer import Spacer
from james.gui.gui_cls import GUI, NO_TOOLTIP, JamesContext, set_context_parameters
from james.helpers.base_elem import Element
from james.helpers.custom_types import Colour, SupportsGetItemColour
from james.helpers.enums import Axis, HAlign, TextAlign, VAlign
from james.helpers.utils import AmbientMessage, get_text_surf

__all__ = [
    "GUI",
    "NO_TOOLTIP",
    "AmbientMessage",
    "Axis",
    "Button",
    "Cell",
    "CircleButton",
    "Collapsible",
    "Colour",
    "Divider",
    "Element",
    "Group",
    "HAlign",
    "HBox",
    "InputBox",
    "JamesContext",
    "Label",
    "Panel",
    "PressAndHoldButton",
    "RectButton",
    "RenderContext",
    "SBox",
    "ScrollableDisplay",
    "Scrollbar",
    "Slider",
    "Spacer",
    "SupportsGetItemColour",
    "Switch",
    "Table",
    "TextAlign",
    "VAlign",
    "VBox",
    "get_text_surf",
    "set_context_parameters",
    "set_cursor_flash_interval",
]
