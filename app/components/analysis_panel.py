import reflex as rx
from app.states.analysis_state import AnalysisState


def metric_item(label: str, value: str | int, icon: str, color: str) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(icon, size=16, class_name=f"text-{color}-600"),
            class_name=f"p-2 bg-{color}-50 rounded-lg mr-3",
        ),
        rx.el.div(
            rx.el.p(label, class_name="text-xs text-gray-500 uppercase font-bold"),
            rx.el.p(value, class_name="text-lg font-bold text-gray-900"),
            class_name="flex flex-col",
        ),
        class_name="flex items-center bg-white p-3 rounded-xl border border-gray-100 shadow-sm",
    )


def analysis_results() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            metric_item(
                "Files Changed", AnalysisState.metrics["files_changed"], "files", "blue"
            ),
            metric_item(
                "Lines Added",
                AnalysisState.metrics["lines_added"],
                "circle_plus",
                "green",
            ),
            metric_item(
                "Lines Removed",
                AnalysisState.metrics["lines_removed"],
                "circle_minus",
                "red",
            ),
            metric_item(
                "Complexity",
                AnalysisState.metrics["complexity_score"],
                "activity",
                "purple",
            ),
            class_name="grid grid-cols-2 gap-3 mb-6",
        ),
        rx.el.div(
            rx.el.button(
                "AI Insights",
                on_click=lambda: AnalysisState.set_active_tab("insights"),
                class_name=rx.cond(
                    AnalysisState.active_tab == "insights",
                    "px-4 py-2 text-sm font-medium text-blue-600 border-b-2 border-blue-600",
                    "px-4 py-2 text-sm font-medium text-gray-500 hover:text-gray-700",
                ),
            ),
            rx.el.button(
                "Changelog",
                on_click=lambda: AnalysisState.set_active_tab("changelog"),
                class_name=rx.cond(
                    AnalysisState.active_tab == "changelog",
                    "px-4 py-2 text-sm font-medium text-blue-600 border-b-2 border-blue-600",
                    "px-4 py-2 text-sm font-medium text-gray-500 hover:text-gray-700",
                ),
            ),
            class_name="flex border-b border-gray-200 mb-4",
        ),
        rx.el.div(
            rx.cond(
                AnalysisState.active_tab == "insights",
                rx.el.div(
                    rx.markdown(
                        AnalysisState.analysis_output,
                        class_name="prose prose-sm max-w-none prose-headings:text-gray-800 prose-p:text-gray-600",
                    ),
                    class_name="bg-gray-50 p-4 rounded-xl border border-gray-200 min-h-[200px]",
                ),
                rx.el.div(
                    rx.markdown(
                        AnalysisState.changelog_output,
                        class_name="prose prose-sm max-w-none prose-headings:text-gray-800 prose-li:text-gray-600",
                    ),
                    class_name="bg-gray-50 p-4 rounded-xl border border-gray-200 min-h-[200px]",
                ),
            ),
            class_name="flex-1 overflow-y-auto",
        ),
        class_name="flex flex-col flex-1",
    )