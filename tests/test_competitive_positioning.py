import json
from pathlib import Path

from analysis.competitive_positioning import (
    EvidenceRef,
    SwotObservation,
    build_competitive_positioning,
    fit_positioning_pca,
)


def observation(company: str, feature: str, value: float, swot: str) -> SwotObservation:
    return SwotObservation(
        company_id=company,
        company_name=company.title(),
        category="developer_tools",
        swot_category=swot,
        feature_id=feature,
        raw_value=value,
        statement=f"{feature}={value}",
        evidence=(EvidenceRef(path=f"evidence/{company}.json", record_ids=(f"{company}-{feature}",)),),
    )


def test_pca_axes_are_derived_and_explanations_keep_evidence():
    observations = []
    for index, company in enumerate(("alpha", "beta", "gamma", "delta"), start=1):
        observations.extend(
            [
                observation(company, "documentary_evidence_depth", index, "strength"),
                observation(company, "source_diversity", index * 2, "strength"),
                observation(company, "repository_scale", 5 - index, "strength"),
            ]
        )
    result = fit_positioning_pca(observations)
    assert len(result["axes"]) == 2
    assert "strategic potential" not in result["axes"][0]["label"].lower()
    assert "execution capability" not in result["axes"][1]["label"].lower()
    assert result["axes"][0]["loadings"]
    first = result["companies"][0]["top_contributions"]["pc1"][0]
    assert first["evidence"][0]["record_ids"]


def test_repository_build_is_reproducible(tmp_path: Path):
    root = Path(__file__).resolve().parents[1]
    result = build_competitive_positioning(root, tmp_path)
    assert result["company_count"] == 18
    assert result["observation_count"] >= 100
    assert (tmp_path / "competitive-positioning.svg").read_text(encoding="utf-8").startswith("<svg")
    saved = json.loads((tmp_path / "positioning.json").read_text(encoding="utf-8"))
    assert saved["input_sha256"]
    assert all(company["top_contributions"]["pc2"] for company in saved["companies"])
