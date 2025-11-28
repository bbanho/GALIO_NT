import docker
import random
import datetime
from typing import TypedDict, Optional, Any
import logging


class ContainerStats(TypedDict):
    cpu_percent: float
    memory_usage: float
    memory_limit: float
    network_rx: float
    network_tx: float


class ContainerInfo(TypedDict):
    id: str
    short_id: str
    name: str
    image: str
    status: str
    state: str
    created: str
    ports: str
    stats: ContainerStats


class ImageInfo(TypedDict):
    id: str
    tags: list[str]
    size: int
    created: str


MOCK_CONTAINERS: list[dict] = [
    {
        "id": "a1b2c3d4e5f6",
        "short_id": "a1b2c3d4",
        "name": "galio-web-frontend",
        "image": "galio/web:latest",
        "status": "running",
        "state": "running",
        "created": "2024-05-20T10:00:00",
        "ports": "0.0.0.0:3000->3000/tcp",
        "stats": {
            "cpu_percent": 12.5,
            "memory_usage": 156.5,
            "memory_limit": 1024,
            "network_rx": 1.2,
            "network_tx": 3.4,
        },
    },
    {
        "id": "f6e5d4c3b2a1",
        "short_id": "f6e5d4c3",
        "name": "galio-api-server",
        "image": "galio/api:v2",
        "status": "running",
        "state": "running",
        "created": "2024-05-20T10:05:00",
        "ports": "0.0.0.0:8000->8000/tcp",
        "stats": {
            "cpu_percent": 45.2,
            "memory_usage": 342.1,
            "memory_limit": 2048,
            "network_rx": 15.4,
            "network_tx": 12.1,
        },
    },
    {
        "id": "1a2b3c4d5e6f",
        "short_id": "1a2b3c4d",
        "name": "postgres-db",
        "image": "postgres:16-alpine",
        "status": "running",
        "state": "running",
        "created": "2024-05-19T08:00:00",
        "ports": "5432/tcp",
        "stats": {
            "cpu_percent": 5.8,
            "memory_usage": 412.0,
            "memory_limit": 4096,
            "network_rx": 45.2,
            "network_tx": 50.1,
        },
    },
    {
        "id": "9z8y7x6w5v4u",
        "short_id": "9z8y7x6w",
        "name": "redis-cache",
        "image": "redis:7",
        "status": "exited",
        "state": "exited",
        "created": "2024-05-21T15:30:00",
        "ports": "6379/tcp",
        "stats": {
            "cpu_percent": 0.0,
            "memory_usage": 0.0,
            "memory_limit": 1024,
            "network_rx": 0.0,
            "network_tx": 0.0,
        },
    },
]


class ContainerService:
    _client = None
    _is_mock = False
    _checked_connection = False

    @classmethod
    def _ensure_client(cls):
        if not cls._checked_connection:
            try:
                cls._client = docker.from_env()
                cls._client.ping()
                cls._is_mock = False
            except Exception as e:
                logging.exception(f"Docker daemon not available: {e}. Using mock data.")
                cls._is_mock = True
            cls._checked_connection = True
        return cls._client

    @classmethod
    def is_mock_mode(cls) -> bool:
        cls._ensure_client()
        return cls._is_mock

    @classmethod
    def list_containers(cls) -> list[ContainerInfo]:
        cls._ensure_client()
        if cls._is_mock:
            for c in MOCK_CONTAINERS:
                if c["state"] == "running":
                    c["stats"]["cpu_percent"] = max(
                        0, min(100, c["stats"]["cpu_percent"] + random.uniform(-2, 2))
                    )
                    c["stats"]["memory_usage"] = max(
                        10, c["stats"]["memory_usage"] + random.uniform(-5, 5)
                    )
            return MOCK_CONTAINERS
        try:
            containers = cls._client.containers.list(all=True)
            result = []
            for c in containers:
                stats = {
                    "cpu_percent": 0.0,
                    "memory_usage": 0.0,
                    "memory_limit": 0.0,
                    "network_rx": 0.0,
                    "network_tx": 0.0,
                }
                state = c.status
                info: ContainerInfo = {
                    "id": c.id,
                    "short_id": c.short_id,
                    "name": c.name,
                    "image": c.image.tags[0] if c.image.tags else str(c.image.id),
                    "status": state,
                    "state": state,
                    "created": c.attrs["Created"],
                    "ports": str(c.ports),
                    "stats": stats,
                }
                result.append(info)
            return result
        except Exception as e:
            logging.exception(f"Error listing containers: {e}")
            return []

    @classmethod
    def get_logs(cls, container_id: str, tail: int = 100) -> str:
        cls._ensure_client()
        if cls._is_mock:
            logs = []
            for i in range(20):
                msg = random.choice(
                    [
                        "INFO: Request processed successfully",
                        "DEBUG: Worker thread active",
                        "INFO: Health check passed",
                    ]
                )
                logs.append(f"[2024-05-22 10:00:{i:02d}] {msg}")
            return """
""".join(logs)
        try:
            container = cls._client.containers.get(container_id)
            return container.logs(tail=tail).decode("utf-8")
        except Exception as e:
            logging.exception(f"Error fetching logs: {e}")
            return f"Error fetching logs: {e}"

    @classmethod
    def perform_action(cls, container_id: str, action: str) -> bool:
        cls._ensure_client()
        if cls._is_mock:
            for c in MOCK_CONTAINERS:
                if c["id"] == container_id or c["short_id"] == container_id:
                    if action == "start":
                        c["status"] = "running"
                        c["state"] = "running"
                    elif action == "stop":
                        c["status"] = "exited"
                        c["state"] = "exited"
                        c["stats"]["cpu_percent"] = 0
                    elif action == "restart":
                        c["status"] = "running"
                        c["state"] = "running"
                    elif action == "remove":
                        MOCK_CONTAINERS.remove(c)
                    return True
            return False
        try:
            container = cls._client.containers.get(container_id)
            if action == "start":
                container.start()
            elif action == "stop":
                container.stop()
            elif action == "restart":
                container.restart()
            elif action == "remove":
                container.remove(force=True)
            return True
        except Exception as e:
            logging.exception(f"Error performing {action} on {container_id}: {e}")
            return False