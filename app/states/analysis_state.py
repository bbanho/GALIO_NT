import reflex as rx
from app.services.snapshot_service import BtrfsSnapshotService
from app.services.diff_analyzer import DiffAnalyzerService, DiffMetrics
from app.services.snapshot_analyzer import SnapshotAnalyzerService


class AnalysisState(rx.State):
    is_analyzing: bool = False
    analysis_output: str = ""
    changelog_output: str = ""
    metrics: DiffMetrics = {
        "files_changed": 0,
        "lines_added": 0,
        "lines_removed": 0,
        "complexity_score": "N/A",
    }
    active_snapshot_id: str = ""
    active_tab: str = "insights"

    @rx.event
    def set_active_tab(self, tab: str):
        self.active_tab = tab

    @rx.event
    async def start_analysis(self, snapshot_id: str):
        self.active_snapshot_id = snapshot_id
        self.is_analyzing = True
        self.analysis_output = ""
        self.changelog_output = ""
        diffs = await BtrfsSnapshotService.get_snapshot_diff(snapshot_id)
        self.metrics = DiffAnalyzerService.calculate_metrics(diffs)
        yield
        diff_text = DiffAnalyzerService.format_diff_for_llm(diffs)
        self.analysis_output = "### 🧠 Analyzing Snapshot..."
        yield
        response_acc = ""
        async for chunk in SnapshotAnalyzerService.analyze_changes(diff_text):
            response_acc += chunk
            self.analysis_output = response_acc
            yield
        self.changelog_output = "Generating changelog..."
        yield
        changelog_acc = ""
        async for chunk in SnapshotAnalyzerService.generate_changelog(diff_text):
            changelog_acc += chunk
            self.changelog_output = changelog_acc
            yield
        self.is_analyzing = False