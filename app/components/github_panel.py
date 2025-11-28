import reflex as rx
from app.states.github_state import GithubState, RepoStats, CommitInfo
from app.states.note_state import NoteState


def auth_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon("github", size=48, class_name="text-gray-900 mb-4"),
            rx.el.h2(
                "GitHub Integration", class_name="text-xl font-bold text-gray-900 mb-2"
            ),
            rx.el.p(
                "Connect your GitHub account to analyze repositories and synthesize knowledge from commit history.",
                class_name="text-gray-500 text-center mb-6 max-w-md",
            ),
            rx.el.div(
                rx.el.input(
                    placeholder="Personal Access Token (ghp_...)",
                    on_change=GithubState.set_token_input,
                    type="password",
                    class_name="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none mb-3",
                    default_value=GithubState.token,
                ),
                rx.el.button(
                    rx.cond(
                        GithubState.is_loading,
                        rx.spinner(size="1"),
                        rx.el.span("Connect Account"),
                    ),
                    on_click=GithubState.authenticate,
                    disabled=GithubState.is_loading,
                    class_name="w-full bg-gray-900 hover:bg-gray-800 text-white font-medium py-2 rounded-lg transition-colors flex justify-center items-center gap-2",
                ),
                rx.cond(
                    GithubState.error_message != "",
                    rx.el.p(
                        GithubState.error_message,
                        class_name="text-red-500 text-sm mt-2 text-center",
                    ),
                ),
                class_name="w-full max-w-sm",
            ),
            class_name="flex flex-col items-center justify-center min-h-[400px] bg-white rounded-xl shadow-sm border border-gray-200 p-8",
        ),
        class_name="flex justify-center items-center h-full p-8",
    )


def repo_card(repo: RepoStats) -> rx.Component:
    return rx.el.button(
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    repo["language"],
                    class_name="text-[10px] font-bold text-blue-600 bg-blue-50 px-2 py-0.5 rounded-full mb-2 inline-block",
                ),
                rx.cond(
                    repo["private"],
                    rx.icon("lock", size=12, class_name="text-gray-400"),
                    rx.fragment(),
                ),
                class_name="flex justify-between items-start w-full",
            ),
            rx.el.h3(
                repo["name"],
                class_name="font-bold text-gray-900 text-left mb-1 truncate w-full",
            ),
            rx.el.p(
                repo["description"],
                class_name="text-xs text-gray-500 text-left line-clamp-2 mb-3 h-8",
            ),
            rx.el.div(
                rx.el.div(
                    rx.icon("star", size=12, class_name="text-yellow-500 mr-1"),
                    rx.el.span(repo["stars"], class_name="text-xs text-gray-600"),
                    class_name="flex items-center",
                ),
                rx.el.span(
                    f"Updated {repo['updated_at']}",
                    class_name="text-[10px] text-gray-400",
                ),
                class_name="flex justify-between items-center w-full mt-auto",
            ),
            class_name="flex flex-col items-start h-full w-full",
        ),
        on_click=lambda: GithubState.select_repo(repo),
        class_name="bg-white hover:bg-gray-50 border border-gray-200 hover:border-blue-300 rounded-xl p-4 transition-all shadow-sm hover:shadow-md h-36",
    )


def commit_item(commit: CommitInfo) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    commit["short_sha"],
                    class_name="font-mono text-xs text-blue-600 bg-blue-50 px-1.5 py-0.5 rounded",
                ),
                rx.el.span(commit["date"], class_name="text-xs text-gray-400 ml-2"),
                class_name="flex items-center mb-1",
            ),
            rx.el.p(
                commit["message"],
                class_name="text-sm text-gray-900 font-medium mb-2 line-clamp-1",
            ),
            rx.el.div(
                rx.el.div(
                    rx.icon("user", size=12, class_name="text-gray-400 mr-1"),
                    rx.el.span(
                        commit["author_name"],
                        class_name="text-xs text-gray-600 truncate max-w-[150px]",
                    ),
                    class_name="flex items-center",
                ),
                rx.el.div(
                    rx.el.span(
                        f"+{commit['stats']['additions']}",
                        class_name="text-xs font-bold text-green-600 mr-2",
                    ),
                    rx.el.span(
                        f"-{commit['stats']['deletions']}",
                        class_name="text-xs font-bold text-red-600",
                    ),
                    class_name="flex items-center",
                ),
                class_name="flex justify-between items-center",
            ),
            class_name="flex flex-col flex-1 min-w-0",
        ),
        rx.el.div(
            rx.cond(
                commit["is_large"],
                rx.el.div(
                    rx.el.button(
                        rx.icon("sparkles", size=14, class_name="mr-1"),
                        "Analyze",
                        on_click=lambda: GithubState.analyze_commit(commit["sha"]),
                        class_name="flex items-center px-3 py-1.5 bg-purple-50 text-purple-700 hover:bg-purple-100 rounded-lg text-xs font-medium transition-colors border border-purple-100 whitespace-nowrap mb-1",
                    ),
                    rx.el.button(
                        rx.icon("book-open", size=14, class_name="mr-1"),
                        "Synthesize",
                        on_click=lambda: NoteState.synthesize_from_commit(
                            GithubState.selected_repo["full_name"],
                            commit["sha"],
                            commit["message"],
                        ),
                        class_name="flex items-center px-3 py-1.5 bg-blue-50 text-blue-700 hover:bg-blue-100 rounded-lg text-xs font-medium transition-colors border border-blue-100 whitespace-nowrap",
                    ),
                    class_name="flex flex-col",
                ),
                rx.el.div(
                    rx.icon("file-diff", size=14, class_name="text-gray-400"),
                    class_name="p-2",
                ),
            ),
            class_name="ml-4 flex items-center",
        ),
        class_name="flex items-center p-4 bg-white border border-gray-100 rounded-xl hover:border-gray-300 transition-colors",
    )


def repo_browser() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2("Repositories", class_name="text-lg font-bold text-gray-900"),
            rx.el.button(
                rx.icon("refresh-cw", size=16),
                on_click=GithubState.fetch_repos,
                class_name="p-2 hover:bg-gray-100 rounded-lg text-gray-500 transition-colors",
            ),
            class_name="flex justify-between items-center mb-4",
        ),
        rx.cond(
            GithubState.is_loading,
            rx.el.div(
                rx.spinner(size="3", class_name="text-blue-600"),
                class_name="flex justify-center py-12",
            ),
            rx.el.div(
                rx.foreach(GithubState.repos, repo_card),
                class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4",
            ),
        ),
        class_name="flex-1 overflow-y-auto p-6",
    )


def commit_browser() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.h2(
                    GithubState.selected_repo["name"],
                    class_name="text-lg font-bold text-gray-900",
                ),
                rx.el.button(
                    "Back",
                    on_click=GithubState.clear_selection,
                    class_name="text-xs text-gray-500 hover:text-gray-900",
                ),
                class_name="flex flex-col",
            ),
            rx.el.label(
                rx.checkbox(
                    checked=GithubState.show_large_only,
                    on_change=GithubState.toggle_large_only,
                    class_name="mr-2",
                ),
                rx.el.span(
                    "Large changes only (>100 lines)",
                    class_name="text-sm text-gray-600",
                ),
                class_name="flex items-center cursor-pointer",
            ),
            class_name="flex justify-between items-center p-6 border-b border-gray-200 bg-white sticky top-0 z-10",
        ),
        rx.el.div(
            rx.cond(
                GithubState.is_loading_commits,
                rx.el.div(
                    rx.spinner(size="2", class_name="text-blue-600"),
                    rx.el.p(
                        "Fetching commit history...",
                        class_name="text-sm text-gray-500 mt-2",
                    ),
                    class_name="flex flex-col items-center justify-center py-12",
                ),
                rx.el.div(
                    rx.foreach(GithubState.filtered_commits, commit_item),
                    class_name="flex flex-col gap-3 p-6",
                ),
            ),
            class_name="flex-1 overflow-y-auto bg-gray-50",
        ),
        class_name="flex flex-col h-full bg-gray-50",
    )


def github_panel() -> rx.Component:
    return rx.el.div(
        rx.cond(
            GithubState.is_authenticated,
            rx.cond(GithubState.selected_repo, commit_browser(), repo_browser()),
            auth_section(),
        ),
        class_name="flex flex-col h-[calc(100vh-4rem)] w-full",
        on_mount=GithubState.on_mount,
    )