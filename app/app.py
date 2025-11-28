import reflex as rx
from app.pages.index import dashboard
from app.pages.deploy import deploy_page
from app.pages.knowledge import knowledge_page

app = rx.App(
    theme=rx.theme(appearance="light"),
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"
    ],
)
app.add_page(dashboard, route="/")
app.add_page(deploy_page, route="/deploy")
app.add_page(knowledge_page, route="/knowledge")