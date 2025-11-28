from typing import TypedDict
from app.services.snapshot_service import FileDiff


class DiffMetrics(TypedDict):
    files_changed: int
    lines_added: int
    lines_removed: int
    complexity_score: str


class DiffAnalyzerService:
    @staticmethod
    def calculate_metrics(diffs: list[FileDiff]) -> DiffMetrics:
        added = 0
        removed = 0
        files = len(diffs)
        for diff in diffs:
            before_lines = diff["content_before"].splitlines()
            after_lines = diff["content_after"].splitlines()
            if diff["status"] == "added":
                added += len(after_lines)
            elif diff["status"] == "deleted":
                removed += len(before_lines)
            else:
                added += max(0, len(after_lines) - len(before_lines))
                removed += max(0, len(before_lines) - len(after_lines))
                added += 2
                removed += 2
        total_changes = added + removed
        complexity = "Low"
        if total_changes > 50:
            complexity = "Medium"
        if total_changes > 200:
            complexity = "High"
        return {
            "files_changed": files,
            "lines_added": added,
            "lines_removed": removed,
            "complexity_score": complexity,
        }

    @staticmethod
    def format_diff_for_llm(diffs: list[FileDiff]) -> str:
        output = []
        for diff in diffs:
            output.append(f"File: {diff['file_path']} ({diff['status']})")
            if diff["status"] != "deleted":
                output.append("+++ New Content:")
                output.append(diff["content_after"])
            if diff["status"] != "added":
                output.append("--- Old Content:")
                output.append(diff["content_before"])
            output.append("---")
        return """
""".join(output)