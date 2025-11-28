import reflex as rx
from app.components.layout import app_layout
from app.components.github_panel import github_panel
from app.components.note_viewer import note_viewer_panel
from app.states.knowledge_state import KnowledgeState
from app.components.knowledge_browser import knowledge_explorer
from app.components.knowledge_query_panel import query_interface, blueprint_generator


class KnowledgeLayoutState(rx.State):
    active_view: str = "repos"
    sub_view: str = "graph"

    @rx.event
    def set_view(self, view: str):
        self.active_view = view

    @rx.event
    def set_sub_view(self, view: str):
        self.sub_view = view


def knowledge_graph_panel() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.button(
                    "Concept Graph",
                    on_click=lambda: KnowledgeLayoutState.set_sub_view("graph"),
                    class_name=rx.cond(
                        KnowledgeLayoutState.sub_view == "graph",
                        "text-sm font-medium text-blue-600 border-b-2 border-blue-600 px-4 py-2",
                        "text-sm font-medium text-gray-500 hover:text-gray-700 px-4 py-2",
                    ),
                ),
                rx.el.button(
                    "Query Engine",
                    on_click=lambda: KnowledgeLayoutState.set_sub_view("query"),
                    class_name=rx.cond(
                        KnowledgeLayoutState.sub_view == "query",
                        "text-sm font-medium text-blue-600 border-b-2 border-blue-600 px-4 py-2",
                        "text-sm font-medium text-gray-500 hover:text-gray-700 px-4 py-2",
                    ),
                ),
                rx.el.button(
                    "Blueprint Gen",
                    on_click=lambda: KnowledgeLayoutState.set_sub_view("blueprint"),
                    class_name=rx.cond(
                        KnowledgeLayoutState.sub_view == "blueprint",
                        "text-sm font-medium text-purple-600 border-b-2 border-purple-600 px-4 py-2",
                        "text-sm font-medium text-gray-500 hover:text-gray-700 px-4 py-2",
                    ),
                ),
                class_name="flex border-b border-gray-200 mb-0 bg-white px-6",
            ),
            class_name="flex flex-col",
        ),
        rx.el.div(
            rx.match(
                KnowledgeLayoutState.sub_view,
                ("graph", knowledge_explorer()),
                ("query", query_interface()),
                ("blueprint", blueprint_generator()),
                knowledge_explorer(),
            ),
            class_name="flex-1 overflow-hidden",
        ),
        class_name="flex flex-col h-full",
        on_mount=KnowledgeState.load_graph,
    )


def knowledge_page() -> rx.Component:
    return app_layout(
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.el.div(
                        rx.el.h1(
                            "Knowledge Synthesis",
                            class_name="text-2xl font-bold text-gray-900 mb-1",
                        ),
                        rx.el.p(
                            "Connect repositories to extract insights and patterns.",
                            class_name="text-sm text-gray-500",
                        ),
                        class_name="flex flex-col",
                    ),
                    rx.el.div(
                        rx.el.button(
                            rx.icon("git-branch", size=16, class_name="mr-2"),
                            "Repositories",
                            on_click=lambda: KnowledgeLayoutState.set_view("repos"),
                            class_name=rx.cond(
                                KnowledgeLayoutState.active_view == "repos",
                                "flex items-center px-4 py-2 bg-gray-900 text-white rounded-lg text-sm font-medium transition-colors",
                                "flex items-center px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg text-sm font-medium transition-colors",
                            ),
                        ),
                        rx.el.button(
                            rx.icon("book", size=16, class_name="mr-2"),
                            "Knowledge Notes",
                            on_click=lambda: KnowledgeLayoutState.set_view("notes"),
                            class_name=rx.cond(
                                KnowledgeLayoutState.active_view == "notes",
                                "flex items-center px-4 py-2 bg-gray-900 text-white rounded-lg text-sm font-medium transition-colors",
                                "flex items-center px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg text-sm font-medium transition-colors",
                            ),
                        ),
                        rx.el.button(
                            rx.icon("network", size=16, class_name="mr-2"),
                            "Graph & Blueprints",
                            on_click=lambda: KnowledgeLayoutState.set_view("graph"),
                            class_name=rx.cond(
                                KnowledgeLayoutState.active_view == "graph",
                                "flex items-center px-4 py-2 bg-gray-900 text-white rounded-lg text-sm font-medium transition-colors",
                                "flex items-center px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg text-sm font-medium transition-colors",
                            ),
                        ),
                        class_name="flex gap-2",
                    ),
                    class_name="flex justify-between items-center",
                ),
                class_name="px-8 pt-8 pb-4 border-b border-gray-200 bg-white",
            ),
            rx.el.div(
                rx.match(
                    KnowledgeLayoutState.active_view,
                    ("repos", github_panel()),
                    ("notes", note_viewer_panel()),
                    ("graph", knowledge_graph_panel()),
                    github_panel(),
                ),
                class_name="flex-1 overflow-hidden",
            ),
            class_name="flex flex-col h-screen bg-gray-50",
        ),
        active_page="knowledge",
    )