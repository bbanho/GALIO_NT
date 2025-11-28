import os
import logging
from typing import TypedDict, Optional
from github import Github, GithubException, Auth
from datetime import datetime


class RepoStats(TypedDict):
    id: int
    name: str
    full_name: str
    description: str
    language: str
    stars: int
    updated_at: str
    private: bool
    html_url: str


class CommitStats(TypedDict):
    additions: int
    deletions: int
    total: int


class CommitInfo(TypedDict):
    sha: str
    short_sha: str
    message: str
    author_name: str
    date: str
    stats: CommitStats
    url: str
    files_changed: int
    is_large: bool


class GithubService:
    _client: Optional[Github] = None
    _token: Optional[str] = None

    @classmethod
    def initialize(cls, token: Optional[str] = None) -> bool:
        """
        Initialize the GitHub client. Prioritizes passed token, then env var.
        """
        api_token = token or os.getenv("GITHUB_TOKEN")
        if not api_token:
            return False
        try:
            auth = Auth.Token(api_token)
            cls._client = Github(auth=auth)
            cls._token = api_token
            cls._client.get_user().login
            return True
        except Exception as e:
            logging.exception(f"GitHub connection failed: {e}")
            cls._client = None
            return False

    @classmethod
    def is_authenticated(cls) -> bool:
        return cls._client is not None

    @classmethod
    def list_repositories(cls, limit: int = 10) -> list[RepoStats]:
        if not cls._client:
            return []
        try:
            repos = []
            user = cls._client.get_user()
            github_repos = user.get_repos(sort="updated", direction="desc")
            for repo in github_repos[:limit]:
                repos.append(
                    RepoStats(
                        id=repo.id,
                        name=repo.name,
                        full_name=repo.full_name,
                        description=repo.description or "No description",
                        language=repo.language or "Unknown",
                        stars=repo.stargazers_count,
                        updated_at=repo.updated_at.strftime("%Y-%m-%d"),
                        private=repo.private,
                        html_url=repo.html_url,
                    )
                )
            return repos
        except GithubException as e:
            logging.exception(f"Error fetching repos: {e}")
            return []

    @classmethod
    def get_commits(cls, repo_full_name: str, limit: int = 20) -> list[CommitInfo]:
        if not cls._client:
            return []
        try:
            repo = cls._client.get_repo(repo_full_name)
            commits_data = []
            for commit in repo.get_commits()[:limit]:
                stats = commit.stats
                total_changes = stats.total
                is_large = total_changes > 100
                commits_data.append(
                    CommitInfo(
                        sha=commit.sha,
                        short_sha=commit.sha[:7],
                        message=commit.commit.message,
                        author_name=commit.commit.author.name,
                        date=commit.commit.author.date.strftime("%Y-%m-%d %H:%M"),
                        stats=CommitStats(
                            additions=stats.additions,
                            deletions=stats.deletions,
                            total=total_changes,
                        ),
                        url=commit.html_url,
                        files_changed=len(commit.files),
                        is_large=is_large,
                    )
                )
            return commits_data
        except GithubException as e:
            logging.exception(f"Error fetching commits for {repo_full_name}: {e}")
            return []

    @classmethod
    def get_commit_diff(cls, repo_full_name: str, sha: str) -> str:
        if not cls._client:
            return ""
        try:
            repo = cls._client.get_repo(repo_full_name)
            commit = repo.get_commit(sha)
            diff_output = []
            diff_output.append(f"Commit: {sha}")
            diff_output.append(f"Message: {commit.commit.message}")
            diff_output.append("-" * 40)
            for file in commit.files:
                diff_output.append(f"File: {file.filename} ({file.status})")
                diff_output.append(f"Changes: +{file.additions} -{file.deletions}")
                if file.patch:
                    diff_output.append("Diff:")
                    diff_output.append(file.patch)
                diff_output.append("-" * 20)
            return """
""".join(diff_output)
        except GithubException as e:
            logging.exception(f"Error fetching diff for {sha}: {e}")
            return f"Error fetching diff: {e}"