import reflex as rx
from app.states.ai_state import AIState, FileContext


def file_item(file: FileContext) -> rx.Component:
    return rx.el.div(
        rx.el.label(
            rx.checkbox(
                checked=file.selected,
                on_change=lambda _: AIState.toggle_file_selection(file.path),
                class_name="mr-2",
            ),
            rx.el.span(file.name, class_name="text-sm text-gray-700 font-medium"),
            class_name="flex items-center cursor-pointer hover:text-blue-600",
        ),
        rx.el.p(file.path, class_name="text-xs text-gray-400 ml-6 truncate"),
        class_name="p-2 hover:bg-gray-50 rounded-md transition-colors",
    )


def git_commit_item(commit: dict) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon("git-commit-horizontal", size=14, class_name="text-gray-400 mt-1"),
            rx.el.div(
                rx.el.p(
                    commit["message"], class_name="text-sm font-medium text-gray-700"
                ),
                rx.el.div(
                    rx.el.span(
                        commit["hash"],
                        class_name="font-mono text-xs text-blue-600 bg-blue-50 px-1 rounded",
                    ),
                    rx.el.span(" • ", class_name="text-gray-400"),
                    rx.el.span(commit["time"], class_name="text-xs text-gray-500"),
                    class_name="flex items-center gap-1 mt-0.5",
                ),
                class_name="flex flex-col",
            ),
            class_name="flex gap-3 items-start",
        ),
        class_name="py-3 border-b border-gray-100 last:border-0",
    )


from app.states.snapshot_state import SnapshotState
from app.components.snapshot_panel import snapshot_panel_content


def context_panel() -> rx.Component:
    return rx.el.aside(
        rx.el.div(
            rx.el.div(
                rx.el.button(
                    "Context",
                    on_click=lambda: SnapshotState.set_tab("context"),
                    class_name=rx.cond(
                        SnapshotState.active_tab == "context",
                        "flex-1 text-sm font-bold text-blue-600 border-b-2 border-blue-600 py-5",
                        "flex-1 text-sm font-bold text-gray-500 py-5 hover:text-gray-700",
                    ),
                ),
                rx.el.button(
                    "Snapshots",
                    on_click=lambda: SnapshotState.set_tab("snapshots"),
                    class_name=rx.cond(
                        SnapshotState.active_tab == "snapshots",
                        "flex-1 text-sm font-bold text-blue-600 border-b-2 border-blue-600 py-5",
                        "flex-1 text-sm font-bold text-gray-500 py-5 hover:text-gray-700",
                    ),
                ),
                class_name="flex w-full",
            ),
            class_name="h-16 flex items-center px-0 border-b border-gray-200",
        ),
        rx.cond(
            SnapshotState.active_tab == "context",
            rx.el.div(
                rx.el.div(
                    rx.el.p(
                        "Prompt Template",
                        class_name="text-xs font-bold text-gray-500 mb-3 uppercase",
                    ),
                    rx.el.select(
                        rx.foreach(
                            AIState.available_templates,
                            lambda item: rx.el.option(item[0], value=item[0]),
                        ),
                        value=AIState.selected_template,
                        on_change=AIState.set_template,
                        class_name="w-full p-2 bg-white border border-gray-200 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none",
                    ),
                    class_name="p-6 border-b border-gray-200 bg-gray-50/50",
                ),
                rx.el.div(
                    rx.el.div(
                        rx.el.p(
                            "Active Files",
                            class_name="text-xs font-bold text-gray-500 uppercase",
                        ),
                        rx.el.button(
                            rx.icon("plus", size=14),
                            class_name="p-1 hover:bg-gray-200 rounded text-gray-500",
                        ),
                        class_name="flex justify-between items-center mb-3",
                    ),
                    rx.el.div(
                        rx.foreach(AIState.active_context_files, file_item),
                        class_name="flex flex-col gap-1",
                    ),
                    class_name="p-6 border-b border-gray-200",
                ),
                rx.el.div(
                    rx.el.p(
                        "Recent Changes",
                        class_name="text-xs font-bold text-gray-500 uppercase mb-3",
                    ),
                    rx.el.div(
                        rx.foreach(AIState.git_history, git_commit_item),
                        class_name="flex flex-col",
                    ),
                    class_name="p-6",
                ),
                class_name="flex-1 overflow-y-auto",
            ),
            snapshot_panel_content(),
        ),
        class_name="w-80 h-screen bg-white border-l border-gray-200 flex flex-col fixed right-0 top-0 z-20 hidden xl:flex",
        on_mount=SnapshotState.load_snapshots,
    )