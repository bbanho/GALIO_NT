import reflex as rx
from app.components.layout import app_layout
from app.components.chat_panel import chat_interface
from app.components.context_viewer import context_panel


def dashboard() -> rx.Component:
    return app_layout(
        rx.el.div(
            rx.el.div(
                chat_interface(),
                class_name="flex-1 flex flex-col min-w-0 mr-0 xl:mr-80",
            ),
            context_panel(),
            class_name="flex h-screen",
        ),
        active_page="dashboard",
    )