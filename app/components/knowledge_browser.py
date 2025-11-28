import reflex as rx
from app.states.knowledge_state import KnowledgeState


def concept_node(concept: dict) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("network", size=16, class_name="text-blue-500"),
                class_name="p-2 bg-blue-50 rounded-full mr-3",
            ),
            rx.el.div(
                rx.el.h4(concept["name"], class_name="font-bold text-gray-900 text-sm"),
                rx.el.span(
                    concept["type"],
                    class_name="text-xs text-gray-500 uppercase font-medium",
                ),
                class_name="flex flex-col",
            ),
            class_name="flex items-center",
        ),
        rx.el.p(
            concept["description"], class_name="text-xs text-gray-600 mt-2 line-clamp-2"
        ),
        on_click=lambda: KnowledgeState.select_concept(concept["name"]),
        class_name="p-3 bg-white border border-gray-200 rounded-xl hover:border-blue-400 hover:shadow-sm cursor-pointer transition-all",
    )


def concept_detail_view() -> rx.Component:
    return rx.cond(
        KnowledgeState.selected_concept,
        rx.el.div(
            rx.el.div(
                rx.el.h3(
                    KnowledgeState.selected_concept["name"],
                    class_name="font-bold text-lg text-gray-900",
                ),
                rx.el.button(
                    rx.icon("x", size=18),
                    on_click=KnowledgeState.clear_selection,
                    class_name="text-gray-400 hover:text-gray-600",
                ),
                class_name="flex justify-between items-center mb-4",
            ),
            rx.el.div(
                rx.el.span(
                    KnowledgeState.selected_concept["type"],
                    class_name="text-xs font-bold text-blue-600 bg-blue-50 px-2 py-1 rounded uppercase",
                ),
                class_name="mb-4",
            ),
            rx.el.p(
                KnowledgeState.selected_concept["description"],
                class_name="text-sm text-gray-700 mb-6",
            ),
            rx.el.h4(
                "Related Notes",
                class_name="text-xs font-bold text-gray-500 uppercase mb-2",
            ),
            rx.cond(
                KnowledgeState.selected_concept["related_notes"],
                rx.foreach(
                    KnowledgeState.selected_concept["related_notes"],
                    lambda nid: rx.el.div(
                        rx.icon("file-text", size=14, class_name="text-gray-400 mr-2"),
                        rx.el.span(nid, class_name="text-xs font-mono text-gray-600"),
                        class_name="flex items-center p-2 bg-gray-50 rounded border border-gray-100 mb-1",
                    ),
                ),
                rx.el.p(
                    "No direct notes linked.", class_name="text-xs text-gray-400 italic"
                ),
            ),
            class_name="p-6 bg-white rounded-xl border border-gray-200 shadow-lg fixed right-8 top-32 w-80 z-20",
        ),
    )


def knowledge_explorer() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3("Concept Graph", class_name="font-bold text-gray-900"),
            rx.el.input(
                placeholder="Filter concepts...",
                on_change=KnowledgeState.set_search_term,
                class_name="text-sm border border-gray-200 rounded-lg p-1.5 w-64",
            ),
            class_name="flex justify-between items-center mb-6",
        ),
        rx.el.div(
            rx.foreach(KnowledgeState.filtered_concepts, concept_node),
            class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4",
        ),
        concept_detail_view(),
        class_name="p-6 h-full overflow-y-auto",
    )