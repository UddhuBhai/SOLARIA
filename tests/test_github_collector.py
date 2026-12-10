import httpx
import pytest

from solaria.github_collector import (
    GitHubCollectorError,
    collect_language_bytes,
    collect_language_report,
    language_percentages,
)


def make_client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_collects_and_aggregates_languages_excluding_forks_and_archived():
    def handler(request):
        if request.url.path == "/users/demo/repos":
            return httpx.Response(200, json=[
                {"fork": False, "archived": False, "languages_url": "https://api.github.com/repos/demo/a/languages"},
                {"fork": True, "archived": False, "languages_url": "https://api.github.com/repos/demo/fork/languages"},
                {"fork": False, "archived": True, "languages_url": "https://api.github.com/repos/demo/old/languages"},
                {"fork": False, "archived": False, "languages_url": "https://api.github.com/repos/demo/b/languages"},
            ])
        if request.url.path.endswith("/a/languages"):
            return httpx.Response(200, json={"Python": 800, "HTML": 200})
        if request.url.path.endswith("/b/languages"):
            return httpx.Response(200, json={"Python": 200, "CSS": 300})
        raise AssertionError(request.url)

    with make_client(handler) as client:
        assert collect_language_bytes("demo", client=client) == {
            "Python": 1000, "CSS": 300, "HTML": 200
        }


def test_percentages_sum_to_one_hundred():
    result = language_percentages({"Python": 700, "JavaScript": 200, "CSS": 100})
    assert result == {"Python": 70.0, "JavaScript": 20.0, "CSS": 10.0}
    assert sum(result.values()) == 100.0


def test_rejects_empty_username():
    with pytest.raises(ValueError):
        collect_language_bytes(" ")


def test_api_rate_limit_has_actionable_error():
    def handler(request):
        return httpx.Response(403, headers={"X-RateLimit-Reset": "123"}, json={"message": "rate limit"})
    with make_client(handler) as client:
        with pytest.raises(GitHubCollectorError, match="GITHUB_TOKEN"):
            collect_language_bytes("demo", client=client)



def test_language_report_includes_repository_and_byte_totals():
    def handler(request):
        if request.url.path == "/users/demo/repos":
            return httpx.Response(200, json=[
                {"fork": False, "archived": False, "languages_url": "https://api.github.com/repos/demo/a/languages"},
                {"fork": True, "archived": False, "languages_url": "https://api.github.com/repos/demo/fork/languages"},
                {"fork": False, "archived": True, "languages_url": "https://api.github.com/repos/demo/old/languages"},
            ])
        if request.url.path.endswith("/a/languages"):
            return httpx.Response(200, json={"Python": 800, "HTML": 200})
        raise AssertionError(request.url)

    with make_client(handler) as client:
        report = collect_language_report("demo", client=client)

    assert report == {
        "repositories_scanned": 1,
        "language_bytes": {"Python": 800, "HTML": 200},
        "total_bytes": 1000,
    }
