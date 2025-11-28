import reflex as rx
from typing import Any, Optional
from app.services.knowledge_graph import KnowledgeGraphService, GraphData, Concept
from app.services.knowledge_query import KnowledgeQueryService
from app.services.note_storage import NoteStorageService


class KnowledgeState(rx.State):
    graph_data: GraphData = {"nodes": [], "links": []}
    concepts: list[Concept] = []
    selected_concept: Optional[Concept] = None
    search_term: str = ""
    query_input: str = ""
    query_result: str = ""
    is_querying: bool = False
    query_history: list[str] = []
    blueprint_requirements: str = ""
    blueprint_output: str = ""
    is_generating_blueprint: bool = False
    active_sub_tab: str = "explorer"

    @rx.event
    def set_sub_tab(self, tab: str):
        self.active_sub_tab = tab

    @rx.event
    async def load_graph(self):
        notes = NoteStorageService.list_notes()
        await KnowledgeGraphService.build_graph_from_notes(notes)
        self.graph_data = KnowledgeGraphService.get_graph_data()
        self.concepts = KnowledgeGraphService.get_concepts()

    @rx.event
    def select_concept(self, concept_name: str):
        for c in self.concepts:
            if c["name"] == concept_name:
                self.selected_concept = c
                break

    @rx.event
    def clear_selection(self):
        self.selected_concept = None

    @rx.event
    def set_search_term(self, term: str):
        self.search_term = term

    @rx.event
    def set_query_input(self, val: str):
        self.query_input = val

    @rx.event
    def set_blueprint_requirements(self, val: str):
        self.blueprint_requirements = val

    @rx.event
    async def run_query(self):
        if not self.query_input:
            return
        self.is_querying = True
        self.query_result = ""
        self.query_history.insert(0, self.query_input)
        async for chunk in KnowledgeQueryService.query_knowledge_base(self.query_input):
            self.query_result += chunk
            yield
        self.is_querying = False

    @rx.event
    async def generate_blueprint(self):
        if not self.blueprint_requirements:
            return
        self.is_generating_blueprint = True
        self.blueprint_output = ""
        async for chunk in KnowledgeQueryService.generate_blueprint(
            self.blueprint_requirements
        ):
            self.blueprint_output += chunk
            yield
        self.is_generating_blueprint = False

    @rx.var
    def filtered_concepts(self) -> list[Concept]:
        if not self.search_term:
            return self.concepts
        return [
            c for c in self.concepts if self.search_term.lower() in c["name"].lower()
        ]