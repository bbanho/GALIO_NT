import reflex as rx
import os
import logging
from typing import Optional
from app.services.github_service import GithubService, RepoStats, CommitInfo


class GithubState(rx.State):
    token: str = ""
    is_authenticated: bool = False
    repos: list[RepoStats] = []
    commits: list[CommitInfo] = []
    selected_repo: Optional[RepoStats] = None
    selected_commit_diff: str = ""
    is_loading: bool = False
    is_loading_commits: bool = False
    error_message: str = ""
    min_lines_filter: int = 100
    show_large_only: bool = False

    @rx.event
    def on_mount(self):
        env_token = os.getenv("GITHUB_TOKEN")
        if env_token:
            self.token = env_token
            return GithubState.authenticate()

    @rx.event
    def set_token_input(self, val: str):
        self.token = val

    @rx.event
    async def authenticate(self):
        self.is_loading = True
        self.error_message = ""
        yield
        success = GithubService.initialize(self.token)
        self.is_authenticated = success
        if success:
            yield GithubState.fetch_repos
        else:
            self.error_message = "Authentication failed. Check your token."
        self.is_loading = False

    @rx.event
    async def fetch_repos(self):
        self.is_loading = True
        yield
        self.repos = GithubService.list_repositories(limit=15)
        self.is_loading = False

    @rx.event
    async def select_repo(self, repo: RepoStats):
        self.selected_repo = repo
        self.commits = []
        self.selected_commit_diff = ""
        yield GithubState.fetch_commits

    @rx.event
    def clear_selection(self):
        self.selected_repo = None
        self.commits = []

    @rx.event
    async def fetch_commits(self):
        if not self.selected_repo:
            return
        self.is_loading_commits = True
        self.error_message = ""
        yield
        try:
            self.commits = GithubService.get_commits(
                self.selected_repo["full_name"], limit=20
            )
        except Exception as e:
            logging.exception(f"Error fetching commits: {e}")
            self.error_message = str(e)
        self.is_loading_commits = False

    @rx.event
    def toggle_large_only(self):
        self.show_large_only = not self.show_large_only

    @rx.event
    async def analyze_commit(self, sha: str):
        if not self.selected_repo:
            return
        self.is_loading = True
        yield
        self.selected_commit_diff = GithubService.get_commit_diff(
            self.selected_repo["full_name"], sha
        )
        self.is_loading = False
        yield rx.toast("Diff loaded for analysis")

    @rx.var
    def filtered_commits(self) -> list[CommitInfo]:
        if not self.show_large_only:
            return self.commits
        return [c for c in self.commits if c["is_large"]]