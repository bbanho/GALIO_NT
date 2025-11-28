import reflex as rx


def sidebar_item(
    icon: str, label: str, path: str = "#", active: bool = False
) -> rx.Component:
    return rx.el.a(
        rx.icon(
            icon, class_name=rx.cond(active, "text-blue-600", "text-gray-500"), size=20
        ),
        rx.el.span(label, class_name="font-medium"),
        href=path,
        class_name=rx.cond(
            active,
            "flex items-center gap-3 px-3 py-2 bg-blue-50 text-blue-700 rounded-lg transition-colors",
            "flex items-center gap-3 px-3 py-2 text-gray-600 hover:bg-gray-50 hover:text-gray-900 rounded-lg transition-colors",
        ),
    )


def app_layout(content: rx.Component, active_page: str = "dashboard") -> rx.Component:
    return rx.el.div(
        rx.el.aside(
            rx.el.div(
                rx.el.div(
                    rx.icon("network", class_name="text-blue-600", size=28),
                    rx.el.span(
                        "Galio",
                        class_name="text-xl font-bold text-gray-900 tracking-tight",
                    ),
                    class_name="flex items-center gap-2 px-2",
                ),
                class_name="h-16 flex items-center px-4 border-b border-gray-200",
            ),
            rx.el.nav(
                rx.el.div(
                    rx.el.p(
                        "PLATFORM",
                        class_name="px-3 text-xs font-semibold text-gray-400 mb-2 mt-4",
                    ),
                    sidebar_item(
                        "layout-dashboard",
                        "Dashboard",
                        path="/",
                        active=active_page == "dashboard",
                    ),
                    sidebar_item(
                        "rocket",
                        "Deploy",
                        path="/deploy",
                        active=active_page == "deploy",
                    ),
                    sidebar_item(
                        "book-open",
                        "Knowledge",
                        path="/knowledge",
                        active=active_page == "knowledge",
                    ),
                    sidebar_item(
                        "folder-git-2", "Projects", active=active_page == "projects"
                    ),
                    sidebar_item("users", "Team", active=active_page == "team"),
                    class_name="flex flex-col gap-1",
                ),
                rx.el.div(
                    rx.el.p(
                        "SETTINGS",
                        class_name="px-3 text-xs font-semibold text-gray-400 mb-2 mt-6",
                    ),
                    sidebar_item(
                        "settings", "Configuration", active=active_page == "settings"
                    ),
                    sidebar_item(
                        "shield-check", "Security", active=active_page == "security"
                    ),
                    class_name="flex flex-col gap-1",
                ),
                class_name="p-4 flex-1 overflow-y-auto",
            ),
            rx.el.div(
                rx.el.div(
                    rx.image(
                        src="/placeholder.svg",
                        class_name="h-8 w-8 rounded-full bg-gray-200",
                    ),
                    rx.el.div(
                        rx.el.p(
                            "Admin User", class_name="text-sm font-medium text-gray-900"
                        ),
                        rx.el.p("Root Hub", class_name="text-xs text-gray-500"),
                        class_name="flex flex-col",
                    ),
                    class_name="flex items-center gap-3",
                ),
                class_name="p-4 border-t border-gray-200",
            ),
            class_name="w-64 h-screen bg-white border-r border-gray-200 flex flex-col fixed left-0 top-0 z-20",
        ),
        rx.el.main(content, class_name="ml-64 min-h-screen bg-gray-50"),
        class_name="font-['Inter'] antialiased",
    )