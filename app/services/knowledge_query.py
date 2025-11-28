from typing import AsyncGenerator, Any
from app.services.ai_service import AIService
from app.services.knowledge_graph import KnowledgeGraphService, Concept


class KnowledgeQueryService:
    @staticmethod
    async def query_knowledge_base(query: str) -> AsyncGenerator[str, None]:
        """
        Translates natural language query into graph insights.
        """
        concepts = KnowledgeGraphService.get_concepts()
        concept_context = """
""".join([f"- {c['name']} ({c['type']}): {c['description']}" for c in concepts])
        system_prompt = f"\n        You are a Knowledge Graph Query Engine.\n        You have access to a graph of technical concepts:\n        {concept_context}\n        \n        Answer the user's query by traversing this knowledge.\n        If they ask for a blueprint, synthesize a solution using these components.\n        Explain connections between concepts clearly.\n        "
        prompt = f"User Query: {query}\n\nProvide a detailed answer based on the knowledge graph."
        async for chunk in AIService.stream_response(
            prompt, "COMPLEX", concept_context, system_prompt
        ):
            yield chunk

    @staticmethod
    async def generate_blueprint(requirements: str) -> AsyncGenerator[str, None]:
        """
        Synthesizes a full-stack architecture blueprint based on known patterns.
        """
        concepts = KnowledgeGraphService.get_concepts()
        patterns = [
            c
            for c in concepts
            if c["type"] in ["pattern", "architecture", "technology"]
        ]
        pattern_context = """
""".join([f"- {c['name']}: {c['description']}" for c in patterns])
        system_prompt = f"\n        You are a Solution Architect.\n        Create a comprehensive SaaS Blueprint for the requested requirements.\n        Use the following known patterns and technologies from our knowledge base where applicable:\n        {pattern_context}\n        \n        Structure the blueprint with:\n        1. High-Level Architecture\n        2. Tech Stack Selection\n        3. Data Model Design\n        4. API Strategy\n        5. Infrastructure & Deployment\n        "
        prompt = (
            f"Requirements: {requirements}\n\nGenerate a Full-Stack SaaS Blueprint."
        )
        async for chunk in AIService.stream_response(
            prompt, "COMPLEX", pattern_context, system_prompt
        ):
            yield chunk

    @staticmethod
    async def explain_concept(concept_name: str) -> AsyncGenerator[str, None]:
        """
        Explains a specific concept within the context of the graph.
        """
        concepts = KnowledgeGraphService.get_concepts()
        target = next(
            (c for c in concepts if c["name"].lower() == concept_name.lower()), None
        )
        if not target:
            yield f"Concept '{concept_name}' not found in knowledge graph."
            return
        context_str = f"Concept: {target['name']}\nDescription: {target['description']}\nType: {target['type']}"
        system_prompt = "Explain this technical concept clearly and concisely, relating it to software architecture."
        async for chunk in AIService.stream_response(
            f"Explain {concept_name}", "SIMPLE", context_str, system_prompt
        ):
            yield chunk