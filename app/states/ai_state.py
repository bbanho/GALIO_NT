import reflex as rx
import asyncio
from typing import Any
from app.services.mock_data import (
    MOCK_PROJECT_FILES,
    MOCK_GIT_HISTORY,
    PROMPT_TEMPLATES,
)
from app.services.ai_service import AIService


class Message(rx.Base):
    role: str
    content: str
    model_used: str = "None"
    timestamp: str = ""


class FileContext(rx.Base):
    name: str
    path: str
    content: str
    selected: bool = False


class AIState(rx.State):
    messages: list[Message] = [
        Message(
            role="system",
            content="Galio AI initialized. Ready to assist with 'Core Architecture'.",
            timestamp="Now",
        )
    ]
    current_input: str = ""
    is_generating: bool = False
    current_model_tier: str = "AUTO"
    project_files: list[dict] = MOCK_PROJECT_FILES
    active_context_files: list[FileContext] = [
        FileContext(name="main.py", path="src/main.py", content="...", selected=True),
        FileContext(name="auth.py", path="src/auth.py", content="...", selected=False),
    ]
    git_history: list[dict] = MOCK_GIT_HISTORY
    selected_template: str = "general"
    available_templates: dict[str, str] = PROMPT_TEMPLATES
    show_snapshot_restore: bool = False

    @rx.event
    def set_template(self, template_key: str):
        self.selected_template = template_key

    @rx.event
    def toggle_file_selection(self, file_path: str):
        new_list = []
        for file in self.active_context_files:
            if file.path == file_path:
                file.selected = not file.selected
            new_list.append(file)
        self.active_context_files = new_list

    @rx.event
    async def handle_submit(self):
        if not self.current_input:
            return
        user_msg = Message(
            role="user", content=self.current_input, timestamp="Just now"
        )
        self.messages.append(user_msg)
        prompt = self.current_input
        self.current_input = ""
        self.is_generating = True
        yield
        if "change" in prompt.lower() or "refactor" in prompt.lower():
            yield rx.toast("🛡️ Creating Pre-Change Snapshot...", duration=2000)
            from app.states.snapshot_state import SnapshotState

            snap_state = await self.get_state(SnapshotState)
            await snap_state.create_auto_snapshot(
                f"Pre-AI: {prompt[:15]}...", ["auto", "pre-ai"]
            )
            yield rx.toast(
                "✅ Snapshot Created. Proceeding to Inference.", duration=2000
            )
        intent = await AIService.determine_intent(prompt)
        context_str = """
""".join(
            [
                f"--- BEGIN FILE: {f.path} ---\n{f.content}\n--- END FILE ---\n"
                for f in self.active_context_files
                if f.selected
            ]
        )
        template_content = self.available_templates.get(
            self.selected_template, "You are a helpful assistant."
        )
        response_content = ""
        self.messages.append(
            Message(
                role="assistant", content="", model_used=intent, timestamp="Thinking..."
            )
        )
        yield
        async for chunk in AIService.stream_response(
            prompt, intent, context_str, template_content
        ):
            response_content += chunk
            self.messages[-1].content = response_content
            yield
        self.is_generating = False

    @rx.event
    async def restore_snapshot(self, snap_id: str):
        from app.states.snapshot_state import SnapshotState

        snap_state = await self.get_state(SnapshotState)
        await snap_state.restore_snapshot_action(snap_id)