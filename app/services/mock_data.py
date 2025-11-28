from typing import TypedDict


class FileNode(TypedDict):
    name: str
    type: str
    children: list["FileNode"]
    content: str


MOCK_PROJECT_FILES: list[FileNode] = [
    {
        "name": "src",
        "type": "folder",
        "children": [
            {
                "name": "main.py",
                "type": "file",
                "content": """import os

def main():
    print('Hello World')

if __name__ == '__main__':
    main()""",
                "children": [],
            },
            {
                "name": "utils.py",
                "type": "file",
                "content": """def helper():
    return True""",
                "children": [],
            },
            {
                "name": "auth.py",
                "type": "file",
                "content": """class Auth:
    def login(self):
        pass""",
                "children": [],
            },
        ],
    },
    {
        "name": "tests",
        "type": "folder",
        "children": [
            {
                "name": "test_main.py",
                "type": "file",
                "content": """from src.main import main

def test_main():
    assert True""",
                "children": [],
            }
        ],
    },
    {"name": "README.md", "type": "file", "content": "# Galio Project", "children": []},
    {
        "name": "requirements.txt",
        "type": "file",
        "content": """reflex==0.4.6
openai
""",
        "children": [],
    },
]
MOCK_GIT_HISTORY = [
    {
        "hash": "a1b2c3d",
        "message": "feat: implement user login",
        "author": "dev@galio.ai",
        "time": "2h ago",
    },
    {
        "hash": "e4f5g6h",
        "message": "fix: typo in dashboard",
        "author": "dev@galio.ai",
        "time": "5h ago",
    },
    {
        "hash": "i7j8k9l",
        "message": "init: project scaffolding",
        "author": "root@galio.ai",
        "time": "1d ago",
    },
]
PROMPT_TEMPLATES = {
    "general": "You are a helpful AI assistant.",
    "code_gen": "You are an expert software engineer. Generate clean, efficient code based on the context.",
    "debug": "You are a debugging expert. Analyze the provided error logs and code context to find the root cause.",
    "refactor": "You are a code quality specialist. Suggest refactoring improvements for maintainability and performance.",
}