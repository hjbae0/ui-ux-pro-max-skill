"""Regression tests for the writing skill search engine."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "search.py"
DATA = ROOT / "data"

# Load this skill's core.py under a unique name. pytest .claude/skills also
# collects ui-ux-pro-max/scripts/core.py, which would otherwise win as `core`.
_spec = importlib.util.spec_from_file_location(
    "writing_search_core", ROOT / "scripts" / "core.py"
)
_core = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(_core)

AVAILABLE_DOMAINS = _core.AVAILABLE_DOMAINS
CSV_CONFIG = _core.CSV_CONFIG
detect_domain = _core.detect_domain
generate_brief = _core.generate_brief
search = _core.search
search_all = _core.search_all


def test_every_domain_file_exists_and_is_searchable():
    for domain, config in CSV_CONFIG.items():
        path = DATA / config["file"]
        assert path.exists(), f"missing {path}"
        result = search("launch", domain=domain, max_results=1)
        assert "error" not in result, result.get("error")
        assert result["count"] >= 1, f"domain {domain} returned no rows for 'launch'"


def test_known_queries_rank_expected_rows():
    linkedin = search("linkedin professional b2b", domain="platform", max_results=1)
    assert "LinkedIn" in linkedin["results"][0]["platform"]

    aida = search("aida attention desire action", domain="formula", max_results=1)
    assert aida["results"][0]["formula_name"] == "AIDA"

    witty = search("witty funny dry sarcastic", domain="tone", max_results=1)
    assert witty["results"][0]["tone_name"] == "Witty"

    thread = search("thread tweetstorm 스레드", domain="format", max_results=1)
    assert thread["results"][0]["format_name"] == "Thread"


def test_korean_keywords_detect_platform():
    assert detect_domain("링크드인 글 써줘") == "platform"
    assert detect_domain("인스타 캡션") == "platform"
    assert detect_domain("트위터 스레드") in {"platform", "format"}


def test_gibberish_returns_empty_not_error():
    result = search("zzqqxx totally made up gibberish", domain="formula", max_results=2)
    assert "error" not in result
    assert result["count"] == 0
    assert result["results"] == []


def test_brief_includes_all_four_sections():
    brief = generate_brief("linkedin saas launch professional founder")
    assert brief["platform"].get("platform")
    assert brief["formula"].get("formula_name")
    assert brief["tone"].get("tone_name")
    assert brief["format"].get("format_name")


def test_korean_brief_falls_back_instead_of_empty_sections():
    brief = generate_brief("링크드인 출시 글")
    assert "LinkedIn" in brief["platform"].get("platform", "")
    assert brief["formula"].get("formula_name")
    assert brief["tone"].get("tone_name")
    assert brief["format"].get("format_name")


def test_brief_platform_and_tone_overrides():
    brief = generate_brief("product launch", platform="instagram caption", tone="playful fun")
    assert "Instagram" in brief["platform"]["platform"]
    assert brief["tone"]["tone_name"] == "Playful"


def test_search_all_returns_multiple_domains():
    results = search_all("launch post", max_results=1)
    assert set(results).issubset(set(AVAILABLE_DOMAINS))
    assert len(results) >= 2


def test_cli_brief_and_json():
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "linkedin launch", "--brief", "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    assert "platform" in payload
    assert "formula" in payload


def test_cli_domain_search():
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "aida", "-d", "formula", "-n", "1"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "AIDA" in proc.stdout


def test_available_domains_are_stable():
    assert AVAILABLE_DOMAINS == ["platform", "formula", "tone", "format"]
