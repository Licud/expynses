"""How pages adapt to the screen: a wide layout for computers, a narrow one for phones.

A page asks `is_narrow(page)` once, when it is built. The shell rebuilds the page
if the window crosses the breakpoint, so nothing here has to watch for resizes.
"""

import flet as ft

from expynses.ui import theme

# Above the width of a large phone on its side, so turning a phone never switches layout.
NARROW_BELOW = 960
NARROW_PADDING = 16  # around the page content
CARD_CHROME = 46  # a chart card's own left and right padding, plus its border


def is_narrow(page: ft.Page) -> bool:
    return bool(page.width) and page.width < NARROW_BELOW


def chart_width(page: ft.Page) -> float | None:
    """The width a chart has inside its card on a narrow screen; None on a wide one,
    where charts simply fill their card."""
    if not is_narrow(page):
        return None
    return max(page.width - 2 * NARROW_PADDING - CARD_CHROME, 200)


def page_frame(header: ft.Control, sections: list[ft.Control], narrow: bool) -> ft.Control:
    """A page: the header, then its sections in a scrolling column.

    On a wide screen the header stays put. On a narrow one it scrolls away with
    the rest, because height is precious there.
    """
    if narrow:
        return ft.Column(
            [header, *sections],
            spacing=16,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    return ft.Column(
        [header, ft.Column(sections, spacing=20, expand=True, scroll=ft.ScrollMode.AUTO)],
        spacing=24,
        expand=True,
    )


def in_pairs(controls: list[ft.Control], spacing: float = 12) -> list[ft.Control]:
    """Rows of two equal columns; an odd one out gets a row to itself.
    Each control must have `expand` set, so it fills its half."""
    return [
        ft.Row(
            controls[i : i + 2],
            spacing=spacing,
            intrinsic_height=True,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        for i in range(0, len(controls), 2)
    ]


def stat_row(tiles: list[ft.Control], narrow: bool) -> ft.Control:
    """Stat tiles side by side, or two to a row on a narrow screen."""
    if narrow:
        return ft.Column(in_pairs(tiles), spacing=12)
    return ft.Row(tiles, spacing=14)


def headline_stats(headline: ft.Control, stats: list[ft.Control], narrow: bool) -> ft.Control:
    """A big figure with supporting ones beside it, or below it on a narrow screen."""
    if narrow:
        headline.expand = None  # it shares a column now, not a row
        return ft.Column(
            [headline, ft.Divider(height=8, color=theme.BORDER), *in_pairs(stats, spacing=16)],
            spacing=12,
        )
    controls = [headline]
    for stat in stats:
        controls += [ft.Container(width=1, height=56, bgcolor=theme.BORDER), stat]
    return ft.Row(controls, spacing=28, vertical_alignment=ft.CrossAxisAlignment.CENTER)


def dialog_style(page: ft.Page) -> dict:
    """AlertDialog arguments that give a phone's dialogs most of the screen."""
    if not is_narrow(page):
        return {}
    return {
        "inset_padding": ft.Padding.symmetric(horizontal=12, vertical=16),
        "title_padding": ft.Padding.only(left=18, right=10, top=14),
        "content_padding": ft.Padding.symmetric(horizontal=18, vertical=14),
    }
