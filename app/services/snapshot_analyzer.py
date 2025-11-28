import logging
from typing import AsyncGenerator
from app.services.ai_service import AIService


class SnapshotAnalyzerService:
    @staticmethod
    async def analyze_changes(diff_text: str) -> AsyncGenerator[str, None]:
        system_prompt = """
You are a Senior Software Architect analyzing a filesystem snapshot diff.
Identify the intent behind these changes. 
Categorize them into: Features, Bug Fixes, Refactoring, or Configuration.
Point out any potential risks or security issues.
Keep the tone professional and concise.
Format the output with Markdown headers.
"""
        prompt = f"Please analyze the following changes:\n\n{diff_text}"
        async for chunk in AIService.stream_response(
            prompt, "COMPLEX", diff_text, system_prompt
        ):
            yield chunk

    @staticmethod
    async def generate_changelog(diff_text: str) -> AsyncGenerator[str, None]:
        system_prompt = """
You are an automated changelog generator.
Create a clean, semantic versioning style changelog based on the provided diffs.
Group changes by: Added, Changed, Deprecated, Removed, Fixed, Security.
Use bullet points.
Do not include preamble or postscript.
"""
        prompt = f"Generate a changelog for these changes:\n\n{diff_text}"
        async for chunk in AIService.stream_response(
            prompt, "COMPLEX", diff_text, system_prompt
        ):
            yield chunk