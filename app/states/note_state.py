import reflex as rx
import asyncio
from typing import Optional
from app.services.note_storage import NoteStorageService, Note
from app.services.note_synthesis import NoteSynthesisService
from app.services.github_service import GithubService


class NoteState(rx.State):
    notes: list[Note] = []
    selected_note: Optional[Note] = None
    is_synthesizing: bool = False
    synthesis_output: str = ""
    active_tab: str = "notes_list"
    filter_category: str = "All"
    search_query: str = ""

    @rx.event
    async def load_notes(self):
        self.notes = NoteStorageService.list_notes()

    @rx.event
    def select_note(self, note: Note):
        self.selected_note = note
        self.active_tab = "note_detail"

    @rx.event
    def back_to_list(self):
        self.selected_note = None
        self.active_tab = "notes_list"

    @rx.event
    def set_category_filter(self, category: str):
        self.filter_category = category

    @rx.event
    def set_search_query(self, query: str):
        self.search_query = query

    @rx.event
    async def synthesize_from_commit(self, repo_name: str, sha: str, message: str):
        self.is_synthesizing = True
        self.synthesis_output = ""
        self.active_tab = "synthesis_preview"
        yield
        diff_text = GithubService.get_commit_diff(repo_name, sha)
        yield
        self.synthesis_output = """> Initializing analysis engine...
"""
        yield
        full_response = ""
        async for chunk in NoteSynthesisService.synthesize_note(
            repo_name, sha, message, diff_text
        ):
            full_response += chunk
            self.synthesis_output = full_response
            yield
        parsed_data = NoteSynthesisService.parse_llm_output(full_response)
        parsed_data["source_commit_sha"] = sha
        parsed_data["repo_name"] = repo_name
        new_note = NoteStorageService.save_note(parsed_data)
        self.notes = NoteStorageService.list_notes()
        self.selected_note = new_note
        self.is_synthesizing = False
        self.active_tab = "note_detail"
        yield rx.toast("Knowledge Note synthesized successfully!")

    @rx.var
    def filtered_notes(self) -> list[Note]:
        filtered = self.notes
        if self.filter_category != "All":
            filtered = [
                n
                for n in filtered
                if n["category"].lower() == self.filter_category.lower()
            ]
        if self.search_query:
            q = self.search_query.lower()
            filtered = [
                n
                for n in filtered
                if q in n["title"].lower() or q in n["summary"].lower()
            ]
        return filtered

    @rx.var
    def categories(self) -> list[str]:
        cats = set([n["category"] for n in self.notes])
        return ["All"] + sorted(list(cats))