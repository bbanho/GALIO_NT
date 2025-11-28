import reflex as rx
from app.components.layout import app_layout
from app.components.container_panel import container_dashboard
from app.states.container_state import ContainerState


def deploy_page() -> rx.Component:
    return app_layout(
        rx.el.div(
            container_dashboard(),
            class_name="flex min-h-screen flex-col",
            on_mount=ContainerState.load_containers,
        ),
        active_page="deploy",
    )