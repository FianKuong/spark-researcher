from __future__ import annotations

from spark_researcher.candidates import _neighborhood_suggestions
from spark_researcher.config import MutationSpec


def _anchor(name: str, value: str) -> dict:
    return {
        "name": name,
        "value": value,
        "metric_value": 1.0,
        "candidate_id": f"{name}-{value}",
        "base_mutations": {name: value},
    }


def _spec(name: str, *, step: str = "0.0001", lower: str = "0.0001", upper: str = "0.0005") -> MutationSpec:
    return MutationSpec(
        name=name,
        file="config.json",
        pattern=f'"{name}":\\s*[0-9.]+',
        template=f'"{name}": {{value}}',
        value_step=step,
        value_range=[lower, upper],
    )


def test_neighborhood_reasons_distinguish_directions() -> None:
    anchors = {"learning_rate": _anchor("learning_rate", "0.0003")}
    specs = {"learning_rate": _spec("learning_rate")}

    trials, reasons = _neighborhood_suggestions(
        anchors,
        specs,
        tested=set(),
        existing=set(),
        limit=4,
    )

    assert len(trials) == 2, "expected one trial per direction (-1, +1)"
    assert len(reasons) == 2
    # The two reasons used to be byte-identical because the text only referenced
    # the anchor and not the new neighbor value.
    assert reasons[0] != reasons[1], reasons
    # Each reason should name its target neighbor value.
    neighbor_values = {trial.mutations["learning_rate"] for trial in trials}
    assert neighbor_values == {"0.0002", "0.0004"}
    for value in neighbor_values:
        assert any(value in reason for reason in reasons), (value, reasons)


def test_neighborhood_reasons_skip_boundary_direction() -> None:
    # learning_rate already sits at the lower bound: only the +1 neighbor is in range.
    anchors = {"learning_rate": _anchor("learning_rate", "0.0001")}
    specs = {"learning_rate": _spec("learning_rate")}

    trials, reasons = _neighborhood_suggestions(
        anchors,
        specs,
        tested=set(),
        existing=set(),
        limit=4,
    )

    assert len(trials) == 1
    assert trials[0].mutations["learning_rate"] == "0.0002"
    assert len(reasons) == 1
    assert "0.0002" in reasons[0]
