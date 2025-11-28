import reflex as rx
from app.services.snapshot_service import BtrfsSnapshotService, Snapshot, FileDiff


class SnapshotState(rx.State):
    snapshots: list[Snapshot] = []
    active_tab: str = "context"
    diff_view_open: bool = False
    current_diff: list[FileDiff] = []
    selected_snapshot_id: str = ""
    new_snapshot_desc: str = ""
    new_snapshot_tags: str = ""

    @rx.event
    async def load_snapshots(self):
        self.snapshots = await BtrfsSnapshotService.list_snapshots("proj-1")

    @rx.event
    async def create_manual_snapshot(self):
        tags_list = [t.strip() for t in self.new_snapshot_tags.split(",") if t.strip()]
        desc = self.new_snapshot_desc or "Manual snapshot"
        await BtrfsSnapshotService.create_snapshot("proj-1", desc, tags_list)
        self.new_snapshot_desc = ""
        self.new_snapshot_tags = ""
        yield SnapshotState.load_snapshots
        yield rx.toast("Snapshot created successfully")

    async def _create_snapshot_internal(self, description: str, tags: list[str]):
        await BtrfsSnapshotService.create_snapshot("proj-1", description, tags)

    @rx.event
    async def create_auto_snapshot(self, description: str, tags: list[str]):
        """External helper to create snapshots from other states"""
        await self._create_snapshot_internal(description, tags)
        yield SnapshotState.load_snapshots

    @rx.event
    async def view_diff(self, snap_id: str):
        self.selected_snapshot_id = snap_id
        self.current_diff = await BtrfsSnapshotService.get_snapshot_diff(snap_id)
        self.diff_view_open = True

    @rx.event
    def close_diff_view(self):
        self.diff_view_open = False
        self.current_diff = []

    @rx.event
    async def restore_snapshot_action(self, snap_id: str):
        success = await BtrfsSnapshotService.restore_snapshot(snap_id)
        if success:
            yield rx.toast(f"System restored to snapshot {snap_id}")
        else:
            yield rx.toast("Failed to restore snapshot")

    @rx.event
    async def delete_snapshot(self, snap_id: str):
        await BtrfsSnapshotService.delete_snapshot(snap_id)
        yield SnapshotState.load_snapshots
        yield rx.toast("Snapshot deleted")

    @rx.event
    def set_tab(self, tab: str):
        self.active_tab = tab
        if tab == "snapshots":
            yield SnapshotState.load_snapshots