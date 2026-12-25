"""The app's look: colours, fonts and small building blocks shared by every page."""

import decimal

from collections.abc import Callable

import flet as ft

# --- Palette (warm dark) ---
BG = "#121010"
SURFACE = "#1a1715"
SURFACE_HIGH = "#231f1c"
SURFACE_HOVER = "#2a2522"
BORDER = "#2c2622"
TEXT = "#ece6df"
TEXT_SOFT = "#bfb5ab"
MUTED = "#857a71"
ACCENT = "#cf7a5c"  # buttons, selection
ACCENT_TEXT = "#e0764f"  # amounts, active labels
ON_ACCENT = "#1a1210"
GREEN = "#6fd1a3"
AMBER = "#e0b15a"
SLATE = "#8fa3b8"
MAUVE = "#c49aa8"  # debits (a warm dusty mauve)
RED = "#e57373"

# --- Shape ---
RADIUS = 14  # cards
RADIUS_SM = 10  # buttons, icon tiles, inputs
CONTROL_HEIGHT = 36  # buttons and the month switcher

# --- Fonts ---
# System fonts for now. Georgia gives the serif headings from the style guide.
BODY_FONT = "Segoe UI"
HEADING_FONT = "Georgia"


def apply_theme(page: ft.Page) -> None:
    scheme = ft.ColorScheme(
        primary=ACCENT,
        on_primary=ON_ACCENT,
        secondary=ACCENT,
        on_secondary=ON_ACCENT,
        secondary_container="#3a2b25",
        on_secondary_container=TEXT,
        surface=SURFACE,
        on_surface=TEXT,
        on_surface_variant=MUTED,
        outline="#4a4039",
        outline_variant=BORDER,
        surface_container_lowest=BG,
        surface_container_low=SURFACE,
        surface_container=SURFACE,
        surface_container_high=SURFACE_HIGH,
        surface_container_highest=SURFACE_HIGH,
        inverse_surface=TEXT,
        on_inverse_surface=BG,
        error=RED,
    )
    theme = ft.Theme(color_scheme=scheme, font_family=BODY_FONT)
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = theme
    page.dark_theme = theme
    page.bgcolor = BG


# --- Text ---


def heading(text: str, size: int = 28, color: str = TEXT) -> ft.Text:
    """A serif heading."""
    return ft.Text(text, size=size, font_family=HEADING_FONT, color=color)


def label_style() -> ft.TextStyle:
    """Small spaced-out uppercase labels, for captions and column headers."""
    return ft.TextStyle(
        size=11,
        letter_spacing=1.2,
        weight=ft.FontWeight.W_600,
        color=MUTED,
    )


def label(text: str) -> ft.Text:
    return ft.Text(text.upper(), style=label_style())


def money(amount: decimal.Decimal) -> str:
    sign = "−" if amount < 0 else ""
    return f"{sign}£{abs(amount):,.2f}"


def tinted(color: str, opacity: float = 0.15) -> str:
    return ft.Colors.with_opacity(opacity, color)


def lighten(color: str, amount: float) -> str:
    """A "#rrggbb" colour moved `amount` (0 to 1) of the way towards white."""
    channels = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(c + (255 - c) * amount):02x}" for c in channels)


# --- Building blocks ---

_HOVER_ANIMATION = ft.Animation(140, ft.AnimationCurve.EASE_OUT)


def hoverable(control: ft.Container, hover_color: str = SURFACE_HIGH) -> ft.Container:
    """Give a container a soft background on mouse-over."""
    resting = control.bgcolor

    def on_hover(e: ft.Event[ft.Container]):
        e.control.bgcolor = hover_color if e.data else resting
        e.control.update()

    control.on_hover = on_hover
    control.animate = _HOVER_ANIMATION
    return control


def card(content: ft.Control, padding: ft.PaddingValue = 20, **kwargs) -> ft.Container:
    """A flat surface with a hairline edge."""
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=SURFACE,
        border=ft.Border.all(1, BORDER),
        border_radius=RADIUS,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        **kwargs,
    )


def card_title(text: str, trailing: ft.Control | None = None, stacked: bool = False) -> ft.Control:
    """A card's heading line, with an optional control on the right, or
    underneath when stacked (for wide controls on narrow screens)."""
    controls: list[ft.Control] = [
        ft.Text(text, size=15, weight=ft.FontWeight.W_600, color=TEXT)
    ]
    if trailing is not None and stacked:
        return ft.Column([*controls, trailing], spacing=8)
    if trailing is not None:
        controls += [ft.Container(expand=True), trailing]
    return ft.Row(controls, vertical_alignment=ft.CrossAxisAlignment.CENTER)


def icon_tile(icon: ft.IconData, color: str, size: int = 34) -> ft.Control:
    """An icon on a tinted rounded square."""
    return ft.Container(
        content=ft.Icon(icon, size=size * 0.5, color=color),
        width=size,
        height=size,
        bgcolor=tinted(color, 0.13),
        border_radius=RADIUS_SM,
        alignment=ft.Alignment.CENTER,
    )


def dot(color: str, size: int = 8) -> ft.Control:
    return ft.Container(width=size, height=size, bgcolor=color, border_radius=size)


def badge(text: str, color: str = MUTED) -> ft.Control:
    """A small rounded count or tag."""
    return ft.Container(
        content=ft.Text(text, size=11, weight=ft.FontWeight.W_600, color=color),
        bgcolor=tinted(color, 0.14),
        border_radius=8,
        padding=ft.Padding.symmetric(horizontal=7, vertical=2),
    )


def bar(parts: list[tuple[float, str]], height: int = 6, track: str = SURFACE_HOVER) -> ft.Control:
    """A rounded horizontal bar split into coloured parts.

    parts are (fraction, colour) pairs; whatever is left over shows the track.
    """
    segments: list[ft.Control] = []
    used = 0
    for fraction, color in parts:
        flex = round(max(fraction, 0) * 1000)
        if flex:
            segments.append(ft.Container(bgcolor=color, expand=flex, height=height))
            used += flex
    if used < 1000:
        segments.append(ft.Container(expand=1000 - used, height=height))
    return ft.Container(
        content=ft.Row(segments, spacing=2 if len(parts) > 1 else 0),
        bgcolor=track,
        border_radius=height,
        height=height,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


def action_button(
    text: str,
    icon: ft.IconData,
    on_click: Callable[[], None],
    primary: bool = True,
    count: int | None = None,
    accent: str | None = None,
) -> ft.Control:
    """A compact header button: solid for the main action, ghost otherwise.

    The accent is the colour of what the button adds (green for income, mauve
    for debits). A main button is filled with it, terracotta when none is given.
    A ghost button's icon wears it, and on hover the button picks up a faint
    tint and border of it. A count, when given and above zero, shows as a small
    pill after the text, in the accent colour.
    """
    fill = accent or ACCENT
    fg = ON_ACCENT if primary else TEXT_SOFT
    icon_color = accent if accent and not primary else fg
    controls: list[ft.Control] = [
        ft.Icon(icon, size=16, color=icon_color),
        ft.Text(text, size=13, weight=ft.FontWeight.W_600, color=fg),
    ]
    if count:
        controls.append(
            ft.Container(
                content=ft.Text(str(count), size=11, weight=ft.FontWeight.W_700, color=ON_ACCENT),
                bgcolor=accent or ACCENT_TEXT,
                border_radius=9,
                height=18,
                padding=ft.Padding.symmetric(horizontal=6),
                alignment=ft.Alignment.CENTER,
            )
        )
    content = ft.Row(controls, spacing=6, tight=True)
    button = ft.Container(
        content=content,
        height=CONTROL_HEIGHT,
        padding=ft.Padding.symmetric(horizontal=14),
        alignment=ft.Alignment.CENTER,
        border_radius=RADIUS_SM,
        bgcolor=fill if primary else SURFACE,
        border=None if primary else ft.Border.all(1, BORDER),
        on_click=lambda _: on_click(),
        tooltip=None,
    )
    if primary:
        return hoverable(button, lighten(fill, 0.12))
    if not accent:
        return hoverable(button, SURFACE_HIGH)

    # Accented ghost: tint the fill and the edge on hover.
    resting_border = button.border
    hover_border = ft.Border.all(1, tinted(accent, 0.45))

    def on_hover(e: ft.Event[ft.Container]):
        hovering = bool(e.data)
        e.control.bgcolor = tinted(accent, 0.10) if hovering else SURFACE
        e.control.border = hover_border if hovering else resting_border
        e.control.update()

    button.on_hover = on_hover
    button.animate = _HOVER_ANIMATION
    return button


def icon_button(icon: ft.IconData, tooltip: str, on_click: Callable[[], None], size: int = 32) -> ft.Control:
    """A small square icon-only button with a hover background."""
    return hoverable(
        ft.Container(
            content=ft.Icon(icon, size=18, color=TEXT_SOFT),
            width=size,
            height=size,
            border_radius=8,
            alignment=ft.Alignment.CENTER,
            tooltip=tooltip,
            on_click=lambda _: on_click(),
        ),
        SURFACE_HOVER,
    )


# --- Toggles ---


def toggle(value: bool = False, **kwargs) -> ft.Switch:
    """A compact switch: no outline, muted when off, terracotta when on.
    Extra keyword arguments (disabled, tooltip, on_change...) go to the Switch."""
    return ft.Switch(
        **kwargs,
        value=value,
        scale=0.8,
        active_color=ON_ACCENT,
        active_track_color=ACCENT,
        inactive_thumb_color=MUTED,
        inactive_track_color=SURFACE_HOVER,
        track_outline_color=ft.Colors.TRANSPARENT,
        material_tap_target_size=ft.MaterialTapTargetSize.SHRINK_WRAP,
    )


def toggle_row(label: str, switch: ft.Switch, visible: bool = True) -> ft.Control:
    """A settings-style row: label on the left, the switch on the right.
    Clicking the label flips the switch too (unless it's disabled)."""

    def flip():
        if switch.disabled:
            return
        switch.value = not switch.value
        switch.update()

    return ft.Container(
        visible=visible,
        content=ft.Row(
            [
                ft.Text(label, size=14, color=TEXT_SOFT, expand=True),
                switch,
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        on_click=lambda _: flip(),
    )
