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

from james.elements.collapsibles import collapsible
from james.elements.containers import (
    alignment_boxes,
    group,
    panel,
    scrollable_display,
    table,
)
from james.elements.interactive_leaves import (
    button,
    input_box,
    press_and_hold_button,
    scrollbar,
)
from james.elements.static_leaves import divider, label, spacer
from james.gui import gui_cls
from james.helpers import base_elem, custom_types, enums, renderer, utils

# Renderer / GUI
set_default_renderer = renderer.set_default_renderer
GUI = gui_cls.GUI
NO_TOOLTIP = gui_cls.NO_TOOLTIP

# Utilities
Element = base_elem.Element
Colour = custom_types.Colour
SupportsGetItemColour = custom_types.SupportsGetItemColour
Axis = enums.Axis
HAlign = enums.HAlign
VAlign = enums.VAlign
AmbientMessage = utils.AmbientMessage
get_text_surf = utils.get_text_surf

# Containers
HBox = alignment_boxes.HBox
VBox = alignment_boxes.VBox
SBox = alignment_boxes.SBox
Collapsible = collapsible.Collapsible
Table = table.Table
Panel = panel.Panel
ScrollableDisplay = scrollable_display.ScrollableDisplay
Group = group.Group

# Interactive elements
RectButton = button.RectButton
CircleButton = button.CircleButton
InputBox = input_box.InputBox
Scrollbar = scrollbar.Scrollbar
PressAndHoldButton = press_and_hold_button.PressAndHoldButton

# Static elements
Spacer = spacer.Spacer
Label = label.Label
TextAlign = enums.TextAlign
Divider = divider.Divider
