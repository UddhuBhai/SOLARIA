"""Fetch and aggregate language byte counts from a GitHub user's repositories."""
from __future__ import annotations

import os
from typing import Any

import httpx

API_ROOT = "https://api.github.com"


class GitHubCollectorError(RuntimeError):
    """Raised when GitHub data cannot be collected reliably."""


def collect_language_report(
    username: str,
    token: str | None = None,
    *,
    include_forks: bool = False,
    per_page: int = 100,
    timeout: float = 20.0,
    client: Any | None = None,
) -> dict[str, int]:
    """Aggregate language bytes across repositories owned by ``username``.

    Public repositories work without a token. Set ``GITHUB_TOKEN`` for a higher
    API rate limit and access to private repositories the token can see.
    Forks are excluded by default to avoid counting copied code as original work.
    """
    username = (username or "").strip()
    if not username:
        raise ValueError("A GitHub username is required")
    if not 1 <= per_page <= 100:
        raise ValueError("per_page must be between 1 and 100")

    token = token or os.getenv("GITHUB_TOKEN")
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "SOLARIA-GitHub-Language-Collector",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    owns_client = client is None
    session = client or httpx.Client(timeout=timeout, headers=headers)
    totals: dict[str, int] = {}
    repositories_scanned = 0

    def get_json(url: str, params: dict[str, Any] | None = None):
        try:
            response = session.get(url, params=params, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status == 404:
                raise GitHubCollectorError(
                    f"GitHub resource not found: {url}. Check the username and repository visibility."
                ) from exc
            if status == 403 or status == 429:
                reset = exc.response.headers.get("X-RateLimit-Reset")
                detail = f" Rate limit reset timestamp: {reset}." if reset else ""
                raise GitHubCollectorError(
                    "GitHub API rate limit or permission limit reached. Set GITHUB_TOKEN and try again." + detail
                ) from exc
            raise GitHubCollectorError(
                f"GitHub API returned HTTP {status} for {url}."
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise GitHubCollectorError(f"Could not read GitHub API response: {exc}") from exc

    try:
        page = 1
        while True:
            repos = get_json(
                f"{API_ROOT}/users/{username}/repos",
                {"type": "owner", "sort": "updated", "per_page": per_page, "page": page},
            )
            if not isinstance(repos, list):
                raise GitHubCollectorError("Unexpected repository-list response from GitHub.")
            if not repos:
                break
            for repo in repos:
                if not isinstance(repo, dict) or repo.get("archived"):
                    continue
                if repo.get("fork") and not include_forks:
                    continue
                languages_url = repo.get("languages_url")
                if not languages_url:
                    continue
                repositories_scanned += 1
                language_bytes = get_json(languages_url)
                if not isinstance(language_bytes, dict):
                    continue
                for language, byte_count in language_bytes.items():
                    if isinstance(byte_count, int) and byte_count > 0:
                        totals[language] = totals.get(language, 0) + byte_count
            if len(repos) < per_page:
                break
            page += 1
    finally:
        if owns_client:
            session.close()

    sorted_totals = dict(sorted(totals.items(), key=lambda item: (-item[1], item[0].lower())))
    return {
        "repositories_scanned": repositories_scanned,
        "language_bytes": sorted_totals,
        "total_bytes": sum(sorted_totals.values()),
    }


def collect_language_bytes(
    username: str,
    token: str | None = None,
    *,
    include_forks: bool = False,
    per_page: int = 100,
    timeout: float = 20.0,
    client: Any | None = None,
) -> dict[str, int]:
    """Backward-compatible helper returning only aggregated language byte counts."""
    report = collect_language_report(
        username,
        token,
        include_forks=include_forks,
        per_page=per_page,
        timeout=timeout,
        client=client,
    )
    return report["language_bytes"]


def language_percentages(language_bytes: dict[str, int], decimals: int = 1) -> dict[str, float]:
    """Convert aggregated byte counts into percentages that sum to 100."""
    valid = {name: value for name, value in language_bytes.items()
             if isinstance(value, (int, float)) and value > 0}
    total = sum(valid.values())
    if total <= 0:
        return {}
    percentages = {name: round(value * 100 / total, decimals)
                   for name, value in valid.items()}
    # Correct rounding drift on the largest language so the total is exactly 100.
    first = max(percentages, key=percentages.get)
    drift = round(100.0 - sum(percentages.values()), decimals)
    percentages[first] = round(percentages[first] + drift, decimals)
    return dict(sorted(percentages.items(), key=lambda item: (-item[1], item[0].lower())))
