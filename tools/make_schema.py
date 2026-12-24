#!/usr/bin/env python3
"""Generates settings-schema.json for the PC Pulse applet."""
import json, sys

def w(on, t, style="auto", label="", color="", arg=""):
    return {"enabled": on, "type": t, "label": label, "style": style, "color": color, "arg": arg, "place": ""}

# Shown on a new computer. The applet drops what the machine does not have after a
# few seconds (_firstRun in applet.js) and adds the battery widgets on a laptop.
# Every other type is offered under "Add a widget" by SettingsUI.py.
DEFAULT_WIDGETS = [
    w(True, "claude_week", "ring", "", "#D97757"),
    w(True, "weather", "auto", "", "#FFD54F"),
    w(True, "cpu", "graph", "", "#5AA9FF"),
    w(True, "ram", "ring", "", "#B48CFF"),
    w(True, "gpu", "ring", "", "#4CD6A0"),
    w(False, "battery", "ring", "", "#81C784"),
    w(False, "bat_time", "text", "", "#81C784"),
    w(False, "bat_power", "graph", "", "#FFB74D"),
    w(True, "uptime"),
]

def color(desc, default, tip=None):
    d = {"type": "colorchooser", "default": default, "description": desc}
    if tip: d["tooltip"] = tip
    return d

def spin(desc, default, lo, hi, step=1, units="", tip=None):
    d = {"type": "spinbutton", "default": default, "min": lo, "max": hi, "step": step,
         "units": units, "description": desc}
    if tip: d["tooltip"] = tip
    return d

def sw(desc, default, tip=None):
    d = {"type": "switch", "default": default, "description": desc}
    if tip: d["tooltip"] = tip
    return d

def combo(desc, default, opts):
    return {"type": "combobox", "default": default, "options": opts, "description": desc}

def entry(desc, default, tip=None):
    d = {"type": "entry", "default": default, "description": desc}
    if tip: d["tooltip"] = tip
    return d

s = {
    "layout": {
        "type": "layout",
        "pages": ["pg_widgets", "pg_look", "pg_clicks", "pg_advanced"],
        "pg_widgets": {"type": "custom", "title": "Widgets", "file": "SettingsUI.py", "widget": "WidgetsPage"},
        "pg_look": {"type": "page", "title": "Look", "sections": ["sec_style", "sec_size", "sec_glass", "sec_text"]},
        "pg_clicks": {"type": "page", "title": "Clicks and warnings", "sections": ["sec_click", "sec_menu", "sec_alerts"]},
        "pg_advanced": {"type": "page", "title": "Advanced", "sections": ["sec_update", "sec_shape", "sec_graphics", "sec_claude", "sec_devices"]},
        "sec_style": {"type": "section", "title": "Style",
                      "keys": ["compact", "show_captions", "show_units", "separators"]},
        "sec_size": {"type": "section", "title": "Size",
                     "keys": ["value_size", "caption_size", "gfx_size", "seg_spacing"]},
        "sec_glass": {"type": "section", "title": "Background",
                      "keys": ["glass_on", "glass_opacity", "glass_top", "glass_bottom", "border_color"]},
        "sec_text": {"type": "section", "title": "Text",
                     "keys": ["value_color", "caption_color", "font_family", "text_shadow"]},
        "sec_click": {"type": "section", "title": "Clicks",
                      "keys": ["left_click", "middle_click", "custom_click_cmd", "ram_click_cmd", "drag_reorder"]},
        "sec_menu": {"type": "section", "title": "Menu",
                     "keys": ["menu_details", "menu_toggles", "stats_cmd"]},
        "sec_alerts": {"type": "section", "title": "Warning colours, for percentages and temperatures",
                       "keys": ["warn_at", "warn_color", "hot_at", "hot_color", "color_value_text"]},
        "sec_update": {"type": "section", "title": "How often things update",
                       "keys": ["refresh_ms", "weather_every", "custom_every", "smooth_samples"]},
        "sec_shape": {"type": "section", "title": "Shape and position",
                      "keys": ["strip_height", "v_offset", "radius", "pad_x", "pad_y", "border_width", "shadow_on", "separator_color", "value_min_width"]},
        "sec_graphics": {"type": "section", "title": "Rings, bars and graphs",
                         "keys": ["ring_width", "bar_width", "graph_width", "graph_points", "track_color", "graph_fill"]},
        "sec_claude": {"type": "section", "title": "Claude Code",
                       "keys": ["claude_show_reset", "claude_stale_hours", "claude_file"]},
        "sec_devices": {"type": "section", "title": "Wireless device batteries",
                        "keys": ["logi_enabled", "logi_every"]},
    },
    # Edited by SettingsUI.py. Kept as type "list" so Cinnamon compares it row by row.
    "widgets": {
        "type": "list", "description": "Widgets",
        "columns": [{"id": "type", "title": "Widget", "type": "string"}],
        "default": DEFAULT_WIDGETS,
    },
    "edit_widget": {"type": "generic", "default": ""},        # widget the panel asks the settings window to open
    "first_run_done": {"type": "generic", "default": False},

    "glass_on": sw("Glass background", True),
    "glass_top": color("Colour, top", "rgb(140,155,195)"),
    "glass_bottom": color("Colour, bottom", "rgb(115,130,172)"),
    "glass_opacity": {"type": "scale", "default": 60, "min": 0, "max": 100, "step": 1, "show-value": True,
                      "description": "Opacity (%)"},
    "border_color": color("Border colour", "rgba(255,255,255,0.38)"),
    "border_width": spin("Border width", 1, 0, 4, 1, "px"),
    "shadow_on": sw("Top highlight line", True),
    "compact": sw("Compact", True, "Short names such as KB, UPT and WX, and tighter spacing"),
    "strip_height": spin("Strip height (0 = panel height minus 8 px)", 0, 0, 120, 1, "px"),
    "v_offset": spin("Vertical nudge (negative = up)", 0, -10, 10, 1, "px"),
    "radius": spin("Corner radius", 15, 0, 30, 1, "px"),
    "pad_x": spin("Inner padding, sides", 10, 0, 30, 1, "px"),
    "pad_y": spin("Inner padding, top and bottom", 0, 0, 10, 1, "px"),
    "seg_spacing": spin("Space between widgets", 4, 0, 30, 1, "px"),
    "separators": sw("Lines between widgets", True),
    "separator_color": color("Line colour", "rgba(255,255,255,0.30)"),
    "gfx_size": spin("Ring and graph size", 22, 12, 34, 1, "px"),
    "ring_width": spin("Ring thickness", 3.2, 1, 8, 0.2, "px"),
    "bar_width": spin("Bar length", 34, 12, 80, 1, "px"),
    "graph_width": spin("Graph width", 34, 16, 120, 1, "px"),
    "graph_points": spin("Graph history", 40, 10, 300, 5, "samples"),
    "track_color": color("Empty track colour", "rgba(255,255,255,0.16)"),
    "graph_fill": sw("Fill under graphs", True),
    "font_family": entry("Font (blank = theme font)", "", "Any installed font, for example Inter, Ubuntu, JetBrains Mono"),
    "show_captions": sw("Show names above the numbers", True),
    "caption_size": spin("Name size", 7, 5, 14, 0.5, "pt"),
    "caption_color": color("Name colour", "rgba(255,255,255,0.80)"),
    "value_size": spin("Number size", 10, 6, 20, 0.5, "pt"),
    "value_color": color("Number colour", "rgb(255,255,255)"),
    "value_min_width": spin("Minimum number width (stops the strip shifting)", 34, 0, 120, 1, "px"),
    "text_shadow": sw("Text shadow", True),
    "show_units": sw("Show units (%, W, GB)", True),
    "warn_at": spin("Warning from", 75, 1, 100, 1, ""),
    "warn_color": color("Warning colour", "rgb(255,179,71)"),
    "hot_at": spin("Critical from", 90, 1, 100, 1, ""),
    "hot_color": color("Critical colour", "rgb(255,107,107)"),
    "color_value_text": sw("Colour the number too", True),
    "refresh_ms": spin("Refresh the panel every", 1000, 250, 10000, 250, "ms"),
    "smooth_samples": spin("GPU smoothing", 3, 1, 20, 1, "samples", "The AMD busy counter jumps a lot; the strip shows the mean of this many readings"),
    "custom_every": spin("Run custom commands every", 30, 1, 3600, 1, "s"),
    "left_click": combo("Left click", "menu", {"Open the menu": "menu", "Open Claude stats page": "stats",
                                                 "Open system monitor": "sysmon", "Open settings": "settings", "Run custom command": "custom"}),
    "middle_click": combo("Middle click", "sysmon", {"Nothing": "none", "Open Claude stats page": "stats",
                                                      "Open system monitor": "sysmon", "Open settings": "settings", "Run custom command": "custom"}),
    "custom_click_cmd": entry("Command for \"Run custom command\"", "gnome-system-monitor"),
    "ram_click_cmd": entry("Command for clicking RAM (optional)", "",
                           "Blank: a click on RAM does the same as a left click anywhere. Example: gnome-system-monitor, or ram-monitor to open RAM Monitor"),
    "menu_details": sw("Menu shows live details", True),
    "menu_toggles": sw("Menu shows on/off switches for widgets", True),
    "claude_file": entry("Limits file (blank = auto)", "",
                         "JSON with rate_limits.seven_day, written by the bundled claude-statusline.py. Auto reads ~/.cache/pc-pulse/claude-limits.json"),
    "claude_stale_hours": spin("Dim the reading when older than", 6, 1, 168, 1, "h"),
    "claude_show_reset": sw("Show days until the limit resets", True),
    "drag_reorder": sw("Drag widgets in the panel to reorder them", True, "Hold left click on a widget, drag it sideways, let go"),
    "logi_enabled": sw("Ask Logitech devices for their exact charge", True,
                       "The Linux driver gives only Full/High/Low for some Logitech mice; this asks the device itself through the receiver"),
    "logi_every": spin("Check Logitech devices every", 5, 1, 60, 1, "min"),
    "weather_units": combo("Units", "celsius", {"Celsius, km/h": "celsius", "Fahrenheit, mph": "fahrenheit"}),
    "weather_every": spin("Update weather every", 15, 5, 180, 5, "min"),
    "weather_caption": combo("Weather caption", "condition", {"Condition (Partly cloudy)": "condition",
                                "Feels like": "feels", "Today low / high": "range", "Plain caption": "plain"}),
    "stats_cmd": entry("Stats page command (optional)", "", "A command that opens your own usage stats page; adds a menu entry and a click action"),
}
for key in ("glass_opacity", "glass_top", "glass_bottom", "border_color"):
    s[key]["dependency"] = "glass_on"
s["caption_size"]["dependency"] = s["caption_color"]["dependency"] = "show_captions"
used = {k for v in s["layout"].values() if isinstance(v, dict) for k in v.get("keys", [])}
own = {"layout", "widgets", "edit_widget", "first_run_done", "weather_units", "weather_caption"}   # SettingsUI.py or hidden
assert used <= set(s) and set(s) - used == own, (used - set(s), (set(s) - used) ^ own)
json.dump(s, open(sys.argv[1], "w"), indent=2, ensure_ascii=False)
print("ok", len(s))
