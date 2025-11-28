import logging
from typing import AsyncGenerator
from app.services.ai_service import AIService
from app.services.note_storage import Note


class NoteSynthesisService:
    @staticmethod
    def chunk_diff(diff_text: str, max_chunk_size: int = 8000) -> list[str]:
        """
        Splits a large diff into manageable chunks for the LLM.
        Ideally splits by file boundaries.
        """
        chunks = []
        current_chunk = []
        current_size = 0
        lines = diff_text.splitlines()
        for line in lines:
            line_len = len(line) + 1
            if line.startswith("diff --git") and current_size > 0:
                if current_size + line_len > max_chunk_size:
                    chunks.append(
                        """
""".join(current_chunk)
                    )
                    current_chunk = []
                    current_size = 0
            current_chunk.append(line)
            current_size += line_len
            if current_size >= max_chunk_size:
                chunks.append(
                    """
""".join(current_chunk)
                )
                current_chunk = []
                current_size = 0
        if current_chunk:
            chunks.append(
                """
""".join(current_chunk)
            )
        return chunks

    @staticmethod
    async def synthesize_note(
        repo_name: str, commit_sha: str, commit_msg: str, diff_text: str
    ) -> AsyncGenerator[str, None]:
        """
        Streams the analysis of a commit to produce a structured note.
        Returns chunks of the raw LLM response.
        """
        chunks = NoteSynthesisService.chunk_diff(diff_text)
        diff_context = chunks[0] if chunks else "No content"
        if len(chunks) > 1:
            diff_context += f"\n\n[... truncated {len(chunks) - 1} more chunks ...]"
        system_prompt = """
You are a Technical Knowledge Synthesizer. 
Your goal is to analyze code changes and produce a structured 'Knowledge Note'.
The note should be written in Markdown.

Structure the note exactly like this:

# [Title: A concise summary of the architectural change or feature]

**Category:** [Feature | Refactor | Bugfix | Architecture | Pattern]
**Tags:** [comma, separated, tags]
**Summary:** [A one-sentence abstract]

## Context & Intent
[Why was this change made? What problem does it solve?]

## Technical Implementation
[How was it solved? Key functions, classes, or patterns used.]

## Key Learnings & Patterns
[Abstract concepts that can be reused. Design patterns identified.]
"""
        prompt = f"\nRepo: {repo_name}\nCommit: {commit_sha}\nMessage: {commit_msg}\n\nDiff Context:\n{diff_context}\n\nPlease synthesize this into a Knowledge Note.\n"
        async for chunk in AIService.stream_response(
            prompt, "COMPLEX", diff_context, system_prompt
        ):
            yield chunk

    @staticmethod
    def parse_llm_output(raw_output: str) -> dict:
        """
        Parses the Markdown output from the LLM into a structured dict for storage.
        This is a basic parser assuming the LLM follows the requested format.
        """
        lines = raw_output.strip().splitlines()
        title = "Untitled Synthesis"
        category = "General"
        tags = []
        summary = ""
        content_lines = []
        header_parsed = False
        for line in lines:
            if line.startswith("# ") and (not header_parsed):
                title = line[2:].strip()
                if title.startswith("[") and title.endswith("]"):
                    title = title[1:-1]
                header_parsed = True
                continue
            if line.startswith("**Category:**"):
                cat_val = line.split(":**", 1)[1].strip()
                if cat_val.startswith("[") and cat_val.endswith("]"):
                    cat_val = cat_val[1:-1]
                category = cat_val
                continue
            if line.startswith("**Tags:**"):
                tag_val = line.split(":**", 1)[1].strip()
                if tag_val.startswith("[") and tag_val.endswith("]"):
                    tag_val = tag_val[1:-1]
                tags = [t.strip() for t in tag_val.split(",")]
                continue
            if line.startswith("**Summary:**"):
                sum_val = line.split(":**", 1)[1].strip()
                if sum_val.startswith("[") and sum_val.endswith("]"):
                    sum_val = sum_val[1:-1]
                summary = sum_val
                continue
            content_lines.append(line)
        return {
            "title": title,
            "category": category,
            "tags": tags,
            "summary": summary,
            "content": """
""".join(content_lines).strip(),
        }