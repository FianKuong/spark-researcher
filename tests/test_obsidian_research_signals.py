from __future__ import annotations

from spark_researcher.obsidian import render_research_signals


def _signal_section_index(lines: list[str], heading: str) -> int:
    for index, line in enumerate(lines):
        if line == heading:
            return index
    raise AssertionError(f"heading {heading!r} not in render output: {lines}")


def test_render_research_signals_keeps_section_separators() -> None:
    output = render_research_signals(
        {
            "research_retry_count": 1,
            "research_escalation_count": 1,
            "citation_check_count": 0,
            "citation_mismatch_count": 0,
            "verifier_selection_count": 0,
            "packet_selection_count": 0,
            "recent": [
                {
                    "signal": "research_escalation",
                    "created_at": "2026-05-20T20:00:00+00:00",
                    "trace_id": "abc",
                    "research_query": "latest api",
                    "implicated_failure_surface": "generic/runner",
                    "sources": [
                        {
                            "note_id": "note-1",
                            "title": "Hi",
                            "domain": "example.com",
                            "url": "https://example.com/a",
                        },
                    ],
                },
                {
                    "signal": "verifier_selection",
                    "created_at": "2026-05-20T20:01:00+00:00",
                    "trace_id": "def",
                    "selected": "a",
                    "decision": "approve",
                    "issue_count": 0,
                    "top_issue": "",
                    "best_next_question": "What next?",
                },
            ],
        }
    )

    lines = output.splitlines()

    # Every `##` and `###` section heading should be preceded by a blank line.
    # Previously the renderer stripped *every* "" entry, collapsing intentional
    # section separators and producing non-CommonMark output.
    for index, line in enumerate(lines):
        if line.startswith("## ") or line.startswith("### "):
            assert index > 0, line
            assert lines[index - 1] == "", (index, line, lines[index - 1])

    # Conditional placeholders for missing fields should still be filtered:
    # `top_issue` was "" in the input, so its bullet must not appear.
    assert not any(line.startswith("- top_issue:") for line in lines), output


def test_render_research_signals_skips_absent_conditional_fields() -> None:
    output = render_research_signals(
        {
            "research_retry_count": 0,
            "research_escalation_count": 0,
            "citation_check_count": 0,
            "citation_mismatch_count": 0,
            "verifier_selection_count": 0,
            "packet_selection_count": 0,
            "recent": [
                {
                    "signal": "research_escalation",
                    "created_at": "2026-05-20T20:00:00+00:00",
                    "trace_id": "abc",
                    # no research_query / implicated_failure_surface / sources / etc.
                },
            ],
        }
    )

    assert "## research_escalation" in output
    assert "- research_query:" not in output
    assert "- selected:" not in output
    assert "### Sources" not in output
