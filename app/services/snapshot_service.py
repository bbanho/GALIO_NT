import asyncio
import uuid
from datetime import datetime
from typing import Optional, TypedDict
from operator import itemgetter


class FileDiff(TypedDict):
    file_path: str
    status: str
    content_before: str
    content_after: str


class Snapshot(TypedDict):
    id: str
    project_id: str
    timestamp: str
    description: str
    tags: list[str]
    author: str
    parent_id: Optional[str]


class BtrfsSnapshotService:
    """
    Service handling Btrfs snapshot operations.
    Currently mocks filesystem operations with in-memory storage.
    """

    _snapshots: list[Snapshot] = []
    _initialized: bool = False

    @classmethod
    def _ensure_init(cls):
        if not cls._initialized:
            cls._snapshots = [
                {
                    "id": "snap-init-001",
                    "project_id": "proj-1",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "description": "Initial project scaffolding",
                    "tags": ["init", "stable"],
                    "author": "system",
                    "parent_id": None,
                }
            ]
            cls._initialized = True

    @classmethod
    async def list_snapshots(cls, project_id: str) -> list[Snapshot]:
        cls._ensure_init()
        await asyncio.sleep(0.1)
        return sorted(cls._snapshots, key=itemgetter("timestamp"), reverse=True)

    @classmethod
    async def create_snapshot(
        cls, project_id: str, description: str, tags: list[str] = None
    ) -> Snapshot:
        cls._ensure_init()
        new_snap: Snapshot = {
            "id": f"snap-{uuid.uuid4().hex[:8]}",
            "project_id": project_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": description,
            "tags": tags or [],
            "author": "user",
            "parent_id": cls._snapshots[0]["id"] if cls._snapshots else None,
        }
        cls._snapshots.insert(0, new_snap)
        await asyncio.sleep(0.3)
        return new_snap

    @classmethod
    async def get_snapshot_diff(cls, snapshot_id: str) -> list[FileDiff]:
        await asyncio.sleep(0.2)
        return [
            {
                "file_path": "src/main.py",
                "status": "modified",
                "content_before": "print('Hello World')",
                "content_after": """import os

def main():
    print('Hello Galio AI')
    # Added feature flag check
    if os.getenv('FEATURE_X'):
        print('Feature X Active')

if __name__ == '__main__':
    main()""",
            },
            {
                "file_path": "config.yaml",
                "status": "added",
                "content_before": "",
                "content_after": """version: 1.0.0
env: production
features:
  x_enabled: true""",
            },
            {
                "file_path": "legacy_module.py",
                "status": "deleted",
                "content_before": "def old_func(): pass",
                "content_after": "",
            },
        ]

    @classmethod
    async def restore_snapshot(cls, snapshot_id: str) -> bool:
        await asyncio.sleep(0.5)
        return True

    @classmethod
    async def delete_snapshot(cls, snapshot_id: str) -> bool:
        cls._snapshots = [s for s in cls._snapshots if s["id"] != snapshot_id]
        return True