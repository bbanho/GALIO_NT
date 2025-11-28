import reflex as rx
import asyncio
from typing import Optional
from app.services.container_service import ContainerService, ContainerInfo


class ContainerState(rx.State):
    containers: list[ContainerInfo] = []
    selected_container: Optional[ContainerInfo] = None
    logs: str = ""
    is_loading: bool = False
    error_message: str = ""
    auto_refresh: bool = False

    @rx.event
    async def load_containers(self):
        self.is_loading = True
        yield
        self.containers = ContainerService.list_containers()
        self.is_loading = False

    @rx.event(background=True)
    async def toggle_auto_refresh(self, enable: bool):
        async with self:
            self.auto_refresh = enable
        while True:
            async with self:
                if not self.auto_refresh:
                    break
                self.containers = ContainerService.list_containers()
                if self.selected_container:
                    for c in self.containers:
                        if c["id"] == self.selected_container["id"]:
                            self.selected_container = c
                            break
            await asyncio.sleep(2)

    @rx.event
    async def select_container(self, container: ContainerInfo):
        self.selected_container = container
        self.logs = ContainerService.get_logs(container["id"])

    @rx.event
    def clear_selection(self):
        self.selected_container = None
        self.logs = ""

    @rx.event
    async def perform_container_action(self, container_id: str, action: str):
        if action in ["start", "restart", "deploy"]:
            from app.states.snapshot_state import SnapshotState

            snap_state = await self.get_state(SnapshotState)
            await snap_state._create_snapshot_internal(
                f"Pre-container-{action}", ["deploy", "auto"]
            )
            yield SnapshotState.load_snapshots
        success = ContainerService.perform_action(container_id, action)
        if success:
            yield rx.toast(f"Container {action} successful")
            yield ContainerState.load_containers
            if (
                self.selected_container
                and self.selected_container["id"] == container_id
            ):
                self.logs = ContainerService.get_logs(container_id)
        else:
            yield rx.toast(f"Failed to {action} container")

    @rx.event
    async def refresh_logs(self):
        if self.selected_container:
            self.logs = ContainerService.get_logs(self.selected_container["id"])