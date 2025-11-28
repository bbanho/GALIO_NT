import reflex as rx
from app.states.snapshot_state import SnapshotState, Snapshot, FileDiff
from app.states.analysis_state import AnalysisState
from app.components.analysis_panel import analysis_results


def diff_file_item(diff: FileDiff) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.span(
                diff["status"].upper(),
                class_name=rx.match(
                    diff["status"],
                    (
                        "modified",
                        "text-blue-600 bg-blue-50 text-[10px] font-bold px-1.5 py-0.5 rounded uppercase",
                    ),
                    (
                        "added",
                        "text-green-600 bg-green-50 text-[10px] font-bold px-1.5 py-0.5 rounded uppercase",
                    ),
                    (
                        "deleted",
                        "text-red-600 bg-red-50 text-[10px] font-bold px-1.5 py-0.5 rounded uppercase",
                    ),
                    "text-gray-600 bg-gray-50 text-[10px] font-bold px-1.5 py-0.5 rounded uppercase",
                ),
            ),
            rx.el.span(
                diff["file_path"], class_name="text-xs font-mono text-gray-700 ml-2"
            ),
            class_name="flex items-center mb-2",
        ),
        rx.el.div(
            rx.el.div(
                diff["content_before"],
                class_name="flex-1 bg-red-50/50 p-2 text-[10px] font-mono text-red-800 whitespace-pre overflow-x-auto border-r border-red-100",
            ),
            rx.el.div(
                diff["content_after"],
                class_name="flex-1 bg-green-50/50 p-2 text-[10px] font-mono text-green-800 whitespace-pre overflow-x-auto",
            ),
            class_name="flex border border-gray-200 rounded overflow-hidden",
        ),
        class_name="mb-4",
    )


def snapshot_card(snap: Snapshot) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    snap["id"].split("-")[-1],
                    class_name="font-mono text-[10px] text-gray-400",
                ),
                rx.el.span(snap["timestamp"], class_name="text-[10px] text-gray-400"),
                class_name="flex justify-between items-center mb-1",
            ),
            rx.el.p(
                snap["description"], class_name="text-sm font-medium text-gray-900 mb-2"
            ),
            rx.el.div(
                rx.foreach(
                    snap["tags"],
                    lambda tag: rx.el.span(
                        tag,
                        class_name="text-[10px] text-blue-600 bg-blue-50 px-1.5 py-0.5 rounded-full border border-blue-100",
                    ),
                ),
                class_name="flex flex-wrap gap-1 mb-3",
            ),
            rx.el.div(
                rx.el.button(
                    rx.icon("file-diff", size=14, class_name="mr-1"),
                    "Diff",
                    on_click=lambda: SnapshotState.view_diff(snap["id"]),
                    class_name="flex items-center px-2 py-1 text-xs font-medium text-gray-600 bg-gray-100 hover:bg-gray-200 rounded transition-colors",
                ),
                rx.el.button(
                    rx.icon("sparkles", size=14, class_name="mr-1"),
                    "Analyze",
                    on_click=lambda: AnalysisState.start_analysis(snap["id"]),
                    class_name="flex items-center px-2 py-1 text-xs font-medium text-purple-600 bg-purple-50 hover:bg-purple-100 rounded transition-colors border border-purple-100",
                ),
                rx.el.button(
                    rx.icon("rotate-ccw", size=14, class_name="mr-1"),
                    "Restore",
                    on_click=lambda: SnapshotState.restore_snapshot_action(snap["id"]),
                    class_name="flex items-center px-2 py-1 text-xs font-medium text-red-600 bg-red-50 hover:bg-red-100 rounded transition-colors border border-red-100 ml-auto",
                ),
                class_name="flex items-center gap-2 w-full",
            ),
            class_name="flex flex-col",
        ),
        class_name="p-3 bg-white border border-gray-200 rounded-lg hover:border-blue-300 transition-colors shadow-sm relative group",
    )


def snapshot_panel_content() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.p(
                "Create Snapshot",
                class_name="text-xs font-bold text-gray-500 uppercase mb-3",
            ),
            rx.el.div(
                rx.el.input(
                    placeholder="Description (e.g., Pre-refactor)",
                    on_change=SnapshotState.set_new_snapshot_desc,
                    class_name="w-full text-xs p-2 border border-gray-200 rounded mb-2 focus:ring-2 focus:ring-blue-500 outline-none",
                    default_value=SnapshotState.new_snapshot_desc,
                ),
                rx.el.input(
                    placeholder="Tags (comma separated)",
                    on_change=SnapshotState.set_new_snapshot_tags,
                    class_name="w-full text-xs p-2 border border-gray-200 rounded mb-2 focus:ring-2 focus:ring-blue-500 outline-none",
                    default_value=SnapshotState.new_snapshot_tags,
                ),
                rx.el.button(
                    rx.icon("camera", size=14, class_name="mr-2"),
                    "Take Snapshot",
                    on_click=SnapshotState.create_manual_snapshot,
                    class_name="w-full flex justify-center items-center bg-blue-600 hover:bg-blue-700 text-white text-xs font-medium py-2 rounded transition-colors",
                ),
                class_name="bg-gray-50/50 p-3 rounded-lg border border-gray-100 mb-4",
            ),
            class_name="p-4 border-b border-gray-200",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    class_name="absolute top-0 bottom-0 left-[19px] w-px bg-gray-200 z-0"
                ),
                rx.foreach(
                    SnapshotState.snapshots,
                    lambda snap: rx.el.div(
                        rx.el.div(
                            class_name="w-2.5 h-2.5 rounded-full bg-white border-2 border-blue-500 z-10 relative mt-4 ml-3.5 shrink-0"
                        ),
                        rx.el.div(snapshot_card(snap), class_name="flex-1 ml-4 mb-4"),
                        class_name="flex items-start relative",
                    ),
                ),
                class_name="relative min-h-0 py-4 pr-4",
            ),
            class_name="flex-1 overflow-y-auto pl-1",
        ),
        rx.cond(
            SnapshotState.diff_view_open,
            rx.el.div(
                rx.el.div(
                    rx.el.div(
                        rx.el.h3("Snapshot Diff", class_name="font-bold text-gray-900"),
                        rx.el.button(
                            rx.icon("x", size=20),
                            on_click=SnapshotState.close_diff_view,
                            class_name="text-gray-500 hover:text-gray-700",
                        ),
                        class_name="flex justify-between items-center p-4 border-b border-gray-200",
                    ),
                    rx.el.div(
                        rx.foreach(SnapshotState.current_diff, diff_file_item),
                        class_name="p-4 max-h-[60vh] overflow-y-auto",
                    ),
                    class_name="bg-white rounded-xl shadow-2xl w-[600px] max-w-[90vw] overflow-hidden",
                ),
                class_name="fixed inset-0 bg-black/20 backdrop-blur-[1px] z-50 flex items-center justify-center",
            ),
        ),
        rx.cond(
            AnalysisState.is_analyzing,
            rx.el.div(
                rx.el.div(
                    rx.el.div(
                        rx.el.h3(
                            "Snapshot Analysis", class_name="font-bold text-gray-900"
                        ),
                        rx.el.button(
                            rx.icon("x", size=20),
                            on_click=AnalysisState.set_is_analyzing(False),
                            class_name="text-gray-500 hover:text-gray-700",
                        ),
                        class_name="flex justify-between items-center p-4 border-b border-gray-200",
                    ),
                    rx.el.div(
                        analysis_results(), class_name="p-6 flex flex-col h-[600px]"
                    ),
                    class_name="bg-white rounded-xl shadow-2xl w-[800px] max-w-[95vw] overflow-hidden",
                ),
                class_name="fixed inset-0 bg-black/20 backdrop-blur-[1px] z-50 flex items-center justify-center",
            ),
        ),
        class_name="flex flex-col h-full",
    )