import reflex as rx
from app.states.ai_state import AIState, Message


def message_bubble(message: Message) -> rx.Component:
    is_user = message.role == "user"
    return rx.el.div(
        rx.el.div(
            rx.cond(
                is_user,
                rx.icon("user", size=16, class_name="text-white"),
                rx.icon("bot", size=16, class_name="text-blue-600"),
            ),
            class_name=rx.cond(
                is_user,
                "w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center shrink-0 mt-1",
                "w-8 h-8 rounded-full bg-blue-100 flex items-center justify-center shrink-0 mt-1",
            ),
        ),
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    rx.cond(is_user, "You", "Galio AI"),
                    class_name="font-semibold text-sm text-gray-900",
                ),
                rx.el.span(message.timestamp, class_name="text-xs text-gray-400 ml-2"),
                rx.cond(
                    message.model_used != "None",
                    rx.el.span(
                        message.model_used,
                        class_name="text-[10px] font-bold text-purple-600 bg-purple-100 px-1.5 py-0.5 rounded ml-2 uppercase",
                    ),
                    rx.fragment(),
                ),
                class_name="flex items-center mb-1",
            ),
            rx.markdown(
                message.content,
                class_name="text-sm text-gray-700 leading-relaxed prose prose-sm max-w-none prose-p:my-1 prose-pre:bg-gray-50 prose-pre:border prose-pre:border-gray-200 prose-code:text-pink-600 prose-code:bg-pink-50 prose-code:px-1 prose-code:rounded",
            ),
            class_name="flex flex-col flex-1 min-w-0",
        ),
        class_name=rx.cond(is_user, "flex gap-4 flex-row-reverse", "flex gap-4"),
    )


from app.states.snapshot_state import SnapshotState


def snapshot_item(snapshot: dict) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon("history", size=14, class_name="text-gray-400"),
            rx.el.span(
                snapshot["description"], class_name="text-xs font-medium text-gray-600"
            ),
            class_name="flex items-center gap-2",
        ),
        rx.el.button(
            "Restore",
            on_click=lambda: SnapshotState.restore_snapshot_action(snapshot["id"]),
            class_name="text-xs text-blue-600 hover:text-blue-800 font-medium",
        ),
        class_name="flex items-center justify-between py-2 px-3 bg-gray-50 rounded border border-gray-100 mb-2",
    )


def chat_interface() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.h2(
                    "Agent Orchestrator", class_name="text-lg font-bold text-gray-900"
                ),
                rx.el.p(
                    "Phase 2: AI Integration & Context Pipeline",
                    class_name="text-sm text-gray-500",
                ),
                class_name="flex flex-col",
            ),
            rx.el.div(
                rx.el.span("Status:", class_name="text-xs text-gray-500 mr-2"),
                rx.el.span(
                    "Connected",
                    class_name="flex items-center gap-1 text-xs font-medium text-green-600",
                ),
                rx.el.div(class_name="w-2 h-2 rounded-full bg-green-500 ml-1"),
                class_name="flex items-center bg-white px-3 py-1.5 rounded-full border border-gray-200 shadow-sm",
            ),
            class_name="h-16 flex items-center justify-between px-8 border-b border-gray-200 bg-white sticky top-0 z-10",
        ),
        rx.el.div(
            rx.el.div(
                rx.foreach(AIState.messages, message_bubble),
                class_name="flex flex-col gap-8 py-6",
            ),
            class_name="flex-1 overflow-y-auto px-8 scroll-smooth",
        ),
        rx.el.div(
            rx.cond(
                SnapshotState.snapshots.length() > 0,
                rx.el.div(
                    rx.el.p(
                        "Recent Snapshots",
                        class_name="text-[10px] font-bold text-gray-400 uppercase mb-2",
                    ),
                    rx.foreach(SnapshotState.snapshots, snapshot_item),
                    class_name="mb-4 max-h-32 overflow-y-auto",
                ),
            ),
            rx.el.form(
                rx.el.div(
                    rx.el.textarea(
                        placeholder="Ask Galio to refactor code, analyze bugs, or generate features...",
                        on_change=AIState.set_current_input,
                        class_name="w-full min-h-[80px] p-4 bg-white border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none resize-none text-sm shadow-sm transition-shadow",
                        default_value=AIState.current_input,
                    ),
                    rx.el.div(
                        rx.el.div(
                            rx.el.button(
                                rx.icon("paperclip", size=18),
                                type="button",
                                class_name="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors",
                            ),
                            rx.el.button(
                                rx.icon("image", size=18),
                                type="button",
                                class_name="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors",
                            ),
                            class_name="flex items-center gap-1",
                        ),
                        rx.el.button(
                            rx.cond(
                                AIState.is_generating,
                                rx.spinner(size="1"),
                                rx.el.span("Send Request"),
                            ),
                            type="submit",
                            disabled=AIState.is_generating,
                            class_name="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2",
                        ),
                        class_name="flex items-center justify-between mt-2 px-1",
                    ),
                    class_name="flex flex-col",
                ),
                on_submit=AIState.handle_submit,
                class_name="w-full",
            ),
            class_name="p-6 border-t border-gray-200 bg-white/80 backdrop-blur-sm",
        ),
        class_name="flex flex-col h-[calc(100vh)] bg-gray-50 w-full relative",
    )