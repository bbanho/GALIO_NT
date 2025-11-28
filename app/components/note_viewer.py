import reflex as rx
from app.states.note_state import NoteState, Note


def note_card(note: Note) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.span(
                note["category"].upper(),
                class_name="text-[10px] font-bold text-blue-600 bg-blue-50 px-2 py-0.5 rounded-full mb-2 inline-block",
            ),
            rx.el.span(
                note["created_at"].split(" ")[0], class_name="text-[10px] text-gray-400"
            ),
            class_name="flex justify-between items-center w-full",
        ),
        rx.el.h3(
            note["title"],
            class_name="font-bold text-gray-900 text-sm mb-1 line-clamp-2",
        ),
        rx.el.p(note["summary"], class_name="text-xs text-gray-500 line-clamp-3 mb-3"),
        rx.el.div(
            rx.foreach(
                note["tags"],
                lambda tag: rx.el.span(
                    "#" + tag, class_name="text-[10px] text-gray-500 mr-2"
                ),
            ),
            class_name="flex flex-wrap mt-auto",
        ),
        on_click=lambda: NoteState.select_note(note),
        class_name="bg-white border border-gray-200 p-4 rounded-xl hover:shadow-md hover:border-blue-300 transition-all cursor-pointer flex flex-col h-48",
    )


def synthesis_preview() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3("Synthesizing Knowledge...", class_name="font-bold text-gray-900"),
            rx.spinner(size="1"),
            class_name="flex justify-between items-center mb-4",
        ),
        rx.el.div(
            rx.markdown(
                NoteState.synthesis_output,
                class_name="prose prose-sm max-w-none prose-pre:bg-gray-900 prose-pre:text-gray-50",
            ),
            class_name="bg-gray-50 p-6 rounded-xl border border-gray-200 overflow-y-auto h-[calc(100vh-20rem)]",
        ),
        class_name="p-6 h-full",
    )


def note_detail_view() -> rx.Component:
    return rx.cond(
        NoteState.selected_note,
        rx.el.div(
            rx.el.div(
                rx.el.button(
                    rx.icon("arrow-left", size=16, class_name="mr-1"),
                    "Back",
                    on_click=NoteState.back_to_list,
                    class_name="flex items-center text-sm text-gray-500 hover:text-gray-900 mb-4",
                ),
                rx.el.div(
                    rx.el.span(
                        NoteState.selected_note["category"],
                        class_name="text-xs font-bold text-purple-600 bg-purple-50 px-2 py-1 rounded uppercase tracking-wide",
                    ),
                    rx.el.span(
                        f"v{NoteState.selected_note['version']}",
                        class_name="text-xs font-mono text-gray-400 ml-2",
                    ),
                    class_name="flex items-center mb-3",
                ),
                rx.el.h1(
                    NoteState.selected_note["title"],
                    class_name="text-3xl font-bold text-gray-900 mb-4",
                ),
                rx.el.div(
                    rx.icon(
                        "git-commit-horizontal",
                        size=14,
                        class_name="text-gray-400 mr-2",
                    ),
                    rx.el.span(
                        f"Source: {NoteState.selected_note['repo_name']} @ {NoteState.selected_note['source_commit_sha'][:7]}",
                        class_name="text-xs font-mono text-gray-500",
                    ),
                    class_name="flex items-center mb-6 pb-6 border-b border-gray-100",
                ),
                rx.markdown(
                    NoteState.selected_note["content"],
                    class_name="prose prose-slate max-w-none",
                ),
                class_name="max-w-3xl mx-auto",
            ),
            class_name="p-8 overflow-y-auto h-full bg-white",
        ),
        rx.el.div("No note selected", class_name="p-8 text-center text-gray-400"),
    )


def note_list_view() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2("Knowledge Notes", class_name="text-lg font-bold text-gray-900"),
            rx.el.div(
                rx.el.select(
                    rx.foreach(
                        NoteState.categories, lambda cat: rx.el.option(cat, value=cat)
                    ),
                    on_change=NoteState.set_category_filter,
                    value=NoteState.filter_category,
                    class_name="text-sm border border-gray-200 rounded-lg p-1.5 bg-white",
                ),
                rx.el.input(
                    placeholder="Search notes...",
                    on_change=NoteState.set_search_query,
                    class_name="text-sm border border-gray-200 rounded-lg p-1.5 w-48 ml-2",
                ),
                class_name="flex items-center",
            ),
            class_name="flex justify-between items-center mb-6",
        ),
        rx.el.div(
            rx.foreach(NoteState.filtered_notes, note_card),
            class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4",
        ),
        class_name="p-6 overflow-y-auto h-full",
    )


def note_viewer_panel() -> rx.Component:
    return rx.el.div(
        rx.match(
            NoteState.active_tab,
            ("notes_list", note_list_view()),
            ("synthesis_preview", synthesis_preview()),
            ("note_detail", note_detail_view()),
            note_list_view(),
        ),
        class_name="h-full w-full bg-gray-50",
        on_mount=NoteState.load_notes,
    )