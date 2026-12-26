import asyncio

from collections.abc import Callable

import flet as ft

from expynses.services.auth import check_password
from expynses.ui import theme


def login_view(page: ft.Page, on_success: Callable[[], None]) -> ft.Control:
    async def unlock():
        button.disabled = True
        password.error = None
        page.update()
        if await asyncio.to_thread(check_password, password.value or ""):
            on_success()
            return
        password.value = ""
        password.error = "Wrong password"
        button.disabled = False
        page.update()
        await password.focus()

    password = ft.TextField(
        label="Password",
        password=True,
        can_reveal_password=True,
        autofocus=True,
        border_radius=10,
        on_submit=unlock,
    )
    button = ft.FilledButton("Unlock", icon=ft.Icons.LOCK_OPEN, on_click=unlock, height=44)

    card = theme.card(
        ft.Column(
            [
                ft.Row([theme.icon_tile(ft.Icons.LOCK_OUTLINE, theme.ACCENT_TEXT), theme.heading("expynses", size=24)],
                       spacing=12),
                password,
                button,
            ],
            spacing=18,
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        padding=24,
        width=340,
    )
    return ft.Container(card, expand=True, alignment=ft.Alignment.CENTER, padding=16)
