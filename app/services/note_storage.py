from typing import TypedDict, Optional
import uuid
from datetime import datetime
from operator import itemgetter


class Note(TypedDict):
    id: str
    title: str
    content: str
    summary: str
    tags: list[str]
    category: str
    source_commit_sha: str
    repo_name: str
    created_at: str
    version: int


class NoteStorageService:
    _notes: list[Note] = []
    _initialized: bool = False

    @classmethod
    def _ensure_init(cls):
        if not cls._initialized:
            cls._notes = [
                {
                    "id": "note-init-001",
                    "title": "Authentication Pattern Analysis",
                    "content": """# Authentication Pattern

The project uses a JWT-based auth flow with a refresh token rotation strategy.

## Key Decisions
- Tokens are short-lived (15min)
- Refresh tokens are stored in HTTPOnly cookies

## Architecture Impact
Requires a dedicated redis instance for token blocklisting.""",
                    "summary": "Analysis of the JWT authentication implementation and its architectural implications.",
                    "tags": ["auth", "security", "architecture"],
                    "category": "architecture",
                    "source_commit_sha": "a1b2c3d",
                    "repo_name": "galio-core",
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "version": 1,
                }
            ]
            cls._initialized = True

    @classmethod
    def list_notes(cls) -> list[Note]:
        cls._ensure_init()
        return sorted(cls._notes, key=itemgetter("created_at"), reverse=True)

    @classmethod
    def get_note(cls, note_id: str) -> Optional[Note]:
        cls._ensure_init()
        for note in cls._notes:
            if note["id"] == note_id:
                return note
        return None

    @classmethod
    def save_note(cls, note_data: dict) -> Note:
        cls._ensure_init()
        new_note: Note = {
            "id": note_data.get("id") or f"note-{uuid.uuid4().hex[:8]}",
            "title": note_data.get("title", "Untitled Note"),
            "content": note_data.get("content", ""),
            "summary": note_data.get("summary", ""),
            "tags": note_data.get("tags", []),
            "category": note_data.get("category", "general"),
            "source_commit_sha": note_data.get("source_commit_sha", ""),
            "repo_name": note_data.get("repo_name", ""),
            "created_at": note_data.get("created_at")
            or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "version": note_data.get("version", 1),
        }
        cls._notes = [n for n in cls._notes if n["id"] != new_note["id"]]
        cls._notes.insert(0, new_note)
        return new_note

    @classmethod
    def delete_note(cls, note_id: str) -> bool:
        cls._ensure_init()
        initial_len = len(cls._notes)
        cls._notes = [n for n in cls._notes if n["id"] != note_id]
        return len(cls._notes) < initial_len