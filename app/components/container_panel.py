import reflex as rx
from app.states.container_state import ContainerState, ContainerInfo


def status_badge(status: str) -> rx.Component:
    return rx.el.span(
        status.upper(),
        class_name=rx.match(
            status,
            (
                "running",
                "bg-green-100 text-green-700 text-[10px] font-bold px-2 py-0.5 rounded-full",
            ),
            (
                "exited",
                "bg-gray-100 text-gray-600 text-[10px] font-bold px-2 py-0.5 rounded-full",
            ),
            (
                "created",
                "bg-blue-100 text-blue-700 text-[10px] font-bold px-2 py-0.5 rounded-full",
            ),
            "bg-gray-100 text-gray-600 text-[10px] font-bold px-2 py-0.5 rounded-full",
        ),
    )


def container_card(container: ContainerInfo) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.h3(
                    container["name"], class_name="font-semibold text-gray-900 text-sm"
                ),
                status_badge(container["status"]),
                class_name="flex justify-between items-center mb-2",
            ),
            rx.el.p(
                container["image"],
                class_name="text-xs text-gray-500 font-mono truncate mb-3",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.span("CPU", class_name="text-[10px] text-gray-400 uppercase"),
                    rx.el.span(
                        f"{container['stats']['cpu_percent']:.1f}%",
                        class_name="text-xs font-bold text-gray-700",
                    ),
                    class_name="flex flex-col",
                ),
                rx.el.div(
                    rx.el.span("MEM", class_name="text-[10px] text-gray-400 uppercase"),
                    rx.el.span(
                        f"{container['stats']['memory_usage']:.0f}MB",
                        class_name="text-xs font-bold text-gray-700",
                    ),
                    class_name="flex flex-col",
                ),
                class_name="grid grid-cols-2 gap-4 mb-4",
            ),
            rx.el.div(
                rx.el.button(
                    rx.icon("play", size=14),
                    on_click=lambda: ContainerState.perform_container_action(
                        container["id"], "start"
                    ),
                    disabled=container["status"] == "running",
                    class_name="p-1.5 rounded hover:bg-green-50 text-green-600 disabled:opacity-30 disabled:hover:bg-transparent",
                ),
                rx.el.button(
                    rx.icon("square", size=14),
                    on_click=lambda: ContainerState.perform_container_action(
                        container["id"], "stop"
                    ),
                    disabled=container["status"] != "running",
                    class_name="p-1.5 rounded hover:bg-red-50 text-red-600 disabled:opacity-30 disabled:hover:bg-transparent",
                ),
                rx.el.button(
                    rx.icon("refresh-cw", size=14),
                    on_click=lambda: ContainerState.perform_container_action(
                        container["id"], "restart"
                    ),
                    class_name="p-1.5 rounded hover:bg-blue-50 text-blue-600",
                ),
                rx.el.button(
                    rx.icon("info", size=14),
                    on_click=lambda: ContainerState.select_container(container),
                    class_name="p-1.5 rounded hover:bg-gray-100 text-gray-600 ml-auto",
                ),
                class_name="flex items-center gap-1 border-t border-gray-100 pt-3",
            ),
            class_name="flex flex-col h-full",
        ),
        class_name="bg-white p-4 rounded-xl border border-gray-200 hover:border-blue-400 hover:shadow-sm transition-all",
    )


def container_details_panel() -> rx.Component:
    return rx.cond(
        ContainerState.selected_container,
        rx.el.div(
            rx.el.div(
                rx.el.h3(
                    ContainerState.selected_container["name"],
                    class_name="font-bold text-lg text-gray-900",
                ),
                rx.el.button(
                    rx.icon("x", size=20),
                    on_click=ContainerState.clear_selection,
                    class_name="text-gray-400 hover:text-gray-600",
                ),
                class_name="flex justify-between items-center mb-4 p-4 border-b border-gray-200",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.span(
                        "ID:", class_name="text-xs font-bold text-gray-500 w-16"
                    ),
                    rx.el.span(
                        ContainerState.selected_container["id"],
                        class_name="text-xs font-mono text-gray-700 truncate",
                    ),
                    class_name="flex items-center mb-2",
                ),
                rx.el.div(
                    rx.el.span(
                        "Image:", class_name="text-xs font-bold text-gray-500 w-16"
                    ),
                    rx.el.span(
                        ContainerState.selected_container["image"],
                        class_name="text-xs font-mono text-gray-700 truncate",
                    ),
                    class_name="flex items-center mb-4",
                ),
                rx.el.div(
                    rx.el.div(
                        rx.el.h4(
                            "Logs",
                            class_name="text-xs font-bold text-gray-900 uppercase mb-2",
                        ),
                        rx.el.button(
                            rx.icon("refresh-cw", size=12),
                            on_click=ContainerState.refresh_logs,
                            class_name="text-gray-400 hover:text-blue-600",
                        ),
                        class_name="flex justify-between items-center",
                    ),
                    rx.el.div(
                        rx.el.code(
                            ContainerState.logs,
                            class_name="text-[10px] font-mono text-gray-300",
                        ),
                        class_name="bg-gray-900 p-3 rounded-lg overflow-x-auto h-64 whitespace-pre",
                    ),
                    class_name="flex flex-col",
                ),
                class_name="p-4 overflow-y-auto",
            ),
            class_name="w-96 bg-white border-l border-gray-200 h-full flex flex-col fixed right-0 top-0 z-30 shadow-xl",
        ),
    )


def container_dashboard() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Container Orchestration", class_name="text-2xl font-bold text-gray-900"
            ),
            rx.el.div(
                rx.el.button(
                    rx.icon("refresh-cw", size=16, class_name="mr-2"),
                    "Refresh",
                    on_click=ContainerState.load_containers,
                    class_name="flex items-center px-3 py-2 bg-white border border-gray-200 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50",
                ),
                rx.el.button(
                    rx.icon("plus", size=16, class_name="mr-2"),
                    "Deploy New",
                    class_name="flex items-center px-3 py-2 bg-blue-600 rounded-lg text-sm font-medium text-white hover:bg-blue-700 ml-2",
                ),
                class_name="flex items-center",
            ),
            class_name="flex justify-between items-center mb-6",
        ),
        rx.el.div(
            rx.foreach(ContainerState.containers, container_card),
            class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6",
        ),
        container_details_panel(),
        class_name="p-8",
    )