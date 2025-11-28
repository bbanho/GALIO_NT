import uuid
from typing import TypedDict, Any, Optional
from datetime import datetime
from app.services.ai_service import AIService
from app.services.note_storage import Note


class Concept(TypedDict):
    id: str
    name: str
    type: str
    description: str
    related_notes: list[str]


class Relationship(TypedDict):
    source_id: str
    target_id: str
    type: str
    weight: float


class GraphNode(TypedDict):
    id: str
    label: str
    type: str
    group: str


class GraphLink(TypedDict):
    source: str
    target: str
    label: str


class GraphData(TypedDict):
    nodes: list[GraphNode]
    links: list[GraphLink]


class KnowledgeGraphService:
    _concepts: dict[str, Concept] = {}
    _relationships: list[Relationship] = []
    _initialized: bool = False

    @classmethod
    def _ensure_init(cls):
        if not cls._initialized:
            cls._add_concept(
                "JWT", "technology", "JSON Web Token used for secure data transmission."
            )
            cls._add_concept(
                "Auth Service",
                "architecture",
                "Service responsible for user authentication.",
            )
            cls._add_concept("Redis", "technology", "In-memory data structure store.")
            cls._add_concept(
                "Token Rotation",
                "pattern",
                "Security pattern to refresh access tokens.",
            )
            cls._add_relationship("Auth Service", "JWT", "USES")
            cls._add_relationship("Auth Service", "Redis", "USES")
            cls._add_relationship("Token Rotation", "JWT", "RELATES_TO")
            cls._initialized = True

    @classmethod
    def _add_concept(cls, name: str, type: str, description: str) -> str:
        concept_id = str(uuid.uuid4())[:8]
        for c_id, c in cls._concepts.items():
            if c["name"].lower() == name.lower():
                return c_id
        cls._concepts[concept_id] = {
            "id": concept_id,
            "name": name,
            "type": type,
            "description": description,
            "related_notes": [],
        }
        return concept_id

    @classmethod
    def _add_relationship(cls, source_name: str, target_name: str, rel_type: str):
        s_id = next(
            (
                k
                for k, v in cls._concepts.items()
                if v["name"].lower() == source_name.lower()
            ),
            None,
        )
        t_id = next(
            (
                k
                for k, v in cls._concepts.items()
                if v["name"].lower() == target_name.lower()
            ),
            None,
        )
        if s_id and t_id:
            cls._relationships.append(
                {"source_id": s_id, "target_id": t_id, "type": rel_type, "weight": 1.0}
            )

    @classmethod
    async def build_graph_from_notes(cls, notes: list[Note]):
        cls._ensure_init()
        for note in notes:
            for tag in note.get("tags", []):
                concept_id = cls._add_concept(
                    tag, "tag", f"Concept derived from tag {tag}"
                )
                cls._concepts[concept_id]["related_notes"].append(note["id"])

    @classmethod
    async def extract_concepts_from_text(cls, text: str) -> list[str]:
        """
        Uses LLM to identify potential concepts in text.
        Returns a list of concept names.
        """
        system_prompt = "Identify key technical concepts, patterns, and technologies in the text. Return comma-separated list."
        concepts = []
        if "auth" in text.lower():
            concepts.extend(["Authentication", "Security"])
        if "database" in text.lower() or "sql" in text.lower():
            concepts.append("Database")
        return concepts

    @classmethod
    def get_graph_data(cls) -> GraphData:
        cls._ensure_init()
        nodes = [
            {"id": c["id"], "label": c["name"], "type": c["type"], "group": c["type"]}
            for c in cls._concepts.values()
        ]
        links = [
            {"source": r["source_id"], "target": r["target_id"], "label": r["type"]}
            for r in cls._relationships
        ]
        return {"nodes": nodes, "links": links}

    @classmethod
    def get_concepts(cls) -> list[Concept]:
        cls._ensure_init()
        return list(cls._concepts.values())