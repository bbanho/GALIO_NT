import reflex as rx
from app.states.knowledge_state import KnowledgeState


def query_interface() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3("Knowledge Query", class_name="font-bold text-gray-900 mb-2"),
            rx.el.p(
                "Ask natural language questions about your project's concepts, patterns, and architecture.",
                class_name="text-sm text-gray-500 mb-6",
            ),
            rx.el.div(
                rx.el.textarea(
                    placeholder="How are the Auth Service and Redis related? What security patterns are we using?",
                    on_change=KnowledgeState.set_query_input,
                    class_name="w-full p-4 bg-white border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none resize-none text-sm shadow-sm mb-3 min-h-[100px]",
                    default_value=KnowledgeState.query_input,
                ),
                rx.el.button(
                    rx.cond(
                        KnowledgeState.is_querying,
                        rx.spinner(size="1"),
                        rx.el.span("Analyze Graph"),
                    ),
                    on_click=KnowledgeState.run_query,
                    disabled=KnowledgeState.is_querying,
                    class_name="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg text-sm font-medium transition-colors flex items-center gap-2 ml-auto",
                ),
                class_name="flex flex-col",
            ),
            class_name="max-w-3xl mx-auto mb-8",
        ),
        rx.cond(
            KnowledgeState.query_result != "",
            rx.el.div(
                rx.el.h4(
                    "Insight",
                    class_name="text-sm font-bold text-gray-900 uppercase mb-3",
                ),
                rx.markdown(
                    KnowledgeState.query_result,
                    class_name="prose prose-sm max-w-none prose-p:text-gray-700 prose-headings:text-gray-900 bg-white p-6 rounded-xl border border-gray-200 shadow-sm",
                ),
                class_name="max-w-3xl mx-auto animate-in fade-in slide-in-from-bottom-4 duration-500",
            ),
        ),
        class_name="p-8 h-full overflow-y-auto",
    )


def blueprint_generator() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3("Blueprint Generator", class_name="font-bold text-gray-900 mb-2"),
            rx.el.p(
                "Synthesize full-stack architectural blueprints based on your knowledge graph patterns.",
                class_name="text-sm text-gray-500 mb-6",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.label(
                        "Requirements",
                        class_name="block text-xs font-bold text-gray-500 uppercase mb-2",
                    ),
                    rx.el.textarea(
                        placeholder="E.g., A scalable e-commerce platform with real-time inventory and JWT auth.",
                        on_change=KnowledgeState.set_blueprint_requirements,
                        class_name="w-full p-4 bg-white border border-gray-200 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-purple-500 outline-none resize-none text-sm shadow-sm min-h-[120px]",
                        default_value=KnowledgeState.blueprint_requirements,
                    ),
                    class_name="mb-4",
                ),
                rx.el.button(
                    rx.cond(
                        KnowledgeState.is_generating_blueprint,
                        rx.spinner(size="1"),
                        rx.el.span("Generate Blueprint"),
                    ),
                    on_click=KnowledgeState.generate_blueprint,
                    disabled=KnowledgeState.is_generating_blueprint,
                    class_name="w-full bg-purple-600 hover:bg-purple-700 text-white py-3 rounded-lg text-sm font-medium transition-colors flex justify-center items-center gap-2",
                ),
                class_name="max-w-xl",
            ),
            class_name="mb-8",
        ),
        rx.cond(
            KnowledgeState.blueprint_output != "",
            rx.el.div(
                rx.el.div(
                    rx.el.h4(
                        "Generated Blueprint",
                        class_name="text-sm font-bold text-purple-900 uppercase",
                    ),
                    rx.el.button(
                        rx.icon("download", size=16),
                        class_name="text-purple-600 hover:text-purple-800",
                    ),
                    class_name="flex justify-between items-center mb-4 pb-2 border-b border-purple-100",
                ),
                rx.markdown(
                    KnowledgeState.blueprint_output,
                    class_name="prose prose-sm max-w-none prose-pre:bg-gray-900 prose-pre:text-gray-50",
                ),
                class_name="bg-purple-50/50 p-8 rounded-xl border border-purple-100 shadow-sm max-w-4xl animate-in fade-in slide-in-from-bottom-4 duration-500",
            ),
        ),
        class_name="p-8 h-full overflow-y-auto",
    )