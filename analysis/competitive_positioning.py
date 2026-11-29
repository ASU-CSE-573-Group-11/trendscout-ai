"""Build a traceable 2D competitive positioning matrix from SWOT evidence.

The analysis does not assign Gartner-style axes in advance. It derives a
structured company-by-feature table from frozen TrendScout evidence, standardizes
the observed values, mean-imputes unavailable values, and uses principal
component analysis to discover the two dimensions with the most variance.

Every plotted coordinate retains feature-level contributions and links back to
the files, record identifiers, and public URLs that produced the feature. The
matrix is descriptive. It is not a company rating, investment recommendation,
or claim that missing public evidence is a company weakness.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import math
import statistics
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import numpy as np


ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class FeatureDefinition:
    feature_id: str
    name: str
    swot_category: str
    interpretation: str
    unit: str


FEATURES: tuple[FeatureDefinition, ...] = (
    FeatureDefinition(
        "documentary_evidence_depth",
        "documentary evidence depth",
        "strength",
        "log count of distinct documentary origin clusters in the frozen study slice",
        "log1p origins",
    ),
    FeatureDefinition(
        "source_diversity",
        "source diversity",
        "strength",
        "number of observed source types represented in the frozen study slice",
        "source types",
    ),
    FeatureDefinition(
        "repository_scale",
        "repository activity scale",
        "strength",
        "log mean of observed weekly default-branch commit counts",
        "log1p weekly commits",
    ),
    FeatureDefinition(
        "hiring_scale",
        "public hiring scale",
        "strength",
        "log count of listings in the latest comparable public career population",
        "log1p listings",
    ),
    FeatureDefinition(
        "repository_growth",
        "repository growth",
        "opportunity",
        "positive relative change from the first four to the last four observed weeks",
        "relative change",
    ),
    FeatureDefinition(
        "hiring_growth",
        "public hiring growth",
        "opportunity",
        "positive relative change in a comparable public career population",
        "relative change",
    ),
    FeatureDefinition(
        "public_voice_attention",
        "public voice attention",
        "opportunity",
        "log count of distinct public-commentary origins linked to the company",
        "log1p origins",
    ),
    FeatureDefinition(
        "repository_decline",
        "repository decline",
        "threat",
        "negative relative change from the first four to the last four observed weeks",
        "relative change magnitude",
    ),
    FeatureDefinition(
        "repository_volatility",
        "repository volatility",
        "weakness",
        "coefficient of variation in observed weekly default-branch commit counts",
        "coefficient of variation",
    ),
    FeatureDefinition(
        "hiring_contraction",
        "public hiring contraction",
        "threat",
        "negative relative change in a comparable public career population",
        "relative change magnitude",
    ),
)

FEATURE_BY_ID = {feature.feature_id: feature for feature in FEATURES}
AXIS_SHORT_NAMES = {
    "documentary_evidence_depth": "documentary depth",
    "source_diversity": "source diversity",
    "repository_scale": "repository activity",
    "hiring_scale": "hiring scale",
    "repository_growth": "repository growth",
    "hiring_growth": "hiring growth",
    "public_voice_attention": "public voice",
    "repository_decline": "repository decline",
    "repository_volatility": "repository volatility",
    "hiring_contraction": "hiring contraction",
}


@dataclass(frozen=True)
class EvidenceRef:
    path: str
    record_ids: tuple[str, ...] = ()
    source_urls: tuple[str, ...] = ()
    note: str | None = None


@dataclass(frozen=True)
class SwotObservation:
    company_id: str
    company_name: str
    category: str
    swot_category: str
    feature_id: str
    raw_value: float
    statement: str
    evidence: tuple[EvidenceRef, ...]

    def as_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["evidence"] = [asdict(item) for item in self.evidence]
        return payload


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _relative_change(first: float, last: float) -> float:
    return (last - first) / (abs(first) + 1.0)


def _company_registry(root: Path) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    cohort = _read_json(root / "data" / "registry" / "cohort.json")
    companies = list(cohort["companies"])
    return companies, {str(item["company_id"]): item for item in companies}


def _documentary_features(root: Path) -> dict[str, dict[str, Any]]:
    paths = [
        root / "evaluation" / "sueda-delivery-corpus" / "study-records.jsonl",
        root / "evaluation" / "sueda-evidence-extension" / "public-voice-records.jsonl",
    ]
    records: list[dict[str, Any]] = []
    for path in paths:
        records.extend(_read_jsonl(path))

    by_company: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        company_id = record.get("company_id")
        if company_id:
            by_company[str(company_id)].append(record)

    output: dict[str, dict[str, Any]] = {}
    for company_id, items in by_company.items():
        origins = {str(item.get("origin_cluster_id")) for item in items if item.get("origin_cluster_id")}
        source_types = {str(item.get("source_type")) for item in items if item.get("source_type")}
        voice_items = [item for item in items if item.get("source_type") == "public_voice"]
        voice_origins = {
            str(item.get("origin_cluster_id")) for item in voice_items if item.get("origin_cluster_id")
        }
        output[company_id] = {
            "origin_count": len(origins),
            "source_type_count": len(source_types),
            "voice_origin_count": len(voice_origins),
            "record_ids": tuple(str(item["record_id"]) for item in items[:8] if item.get("record_id")),
            "source_urls": tuple(
                dict.fromkeys(str(item["source_url"]) for item in items if item.get("source_url"))
            )[:8],
        }
    return output


def _repository_features(root: Path) -> dict[str, dict[str, Any]]:
    path = root / "evaluation" / "cohort-history-v2" / "signals" / "series.json"
    series = _read_json(path)
    weekly: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    record_ids: dict[str, list[str]] = defaultdict(list)
    for item in series:
        if item.get("signal_family") != "github" or item.get("metric") != "commits":
            continue
        company_id = str(item.get("company_id"))
        for point in item.get("points", []):
            if point.get("value_state") != "observed":
                continue
            weekly[company_id][str(point["iso_week"])] += float(point["value"])
            record_ids[company_id].extend(str(value) for value in point.get("record_ids", []))

    output: dict[str, dict[str, Any]] = {}
    for company_id, weeks in weekly.items():
        values = [weeks[key] for key in sorted(weeks)]
        if not values:
            continue
        split = max(1, len(values) // 2)
        first = statistics.fmean(values[:split])
        last = statistics.fmean(values[-split:])
        change = _relative_change(first, last)
        mean = statistics.fmean(values)
        volatility = statistics.pstdev(values) / (mean + 1.0) if len(values) > 1 else 0.0
        output[company_id] = {
            "weekly_values": values,
            "mean": mean,
            "change": change,
            "volatility": volatility,
            "record_ids": tuple(dict.fromkeys(record_ids[company_id]))[:10],
        }
    return output


def _complete_job_comparisons(root: Path) -> dict[str, dict[str, Any]]:
    sources = [
        (root / "evaluation" / "cohort-ats-history" / "review.json", "complete_official_ats_board"),
        (root / "evaluation" / "cohort-history-followup" / "review.json", "complete_official_career_list"),
        (root / "evaluation" / "remaining-history-discovery" / "review.json", None),
    ]
    candidates: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for path, default_population in sources:
        if not path.exists():
            continue
        payload = _read_json(path)
        for item in payload.get("comparisons", []):
            population = item.get("population") or default_population
            if population not in {"complete_official_ats_board", "complete_official_career_list"}:
                continue
            normalized = dict(item)
            normalized["population"] = population
            normalized["source_path"] = str(path.relative_to(root))
            if "baseline_listed" not in normalized:
                normalized["baseline_listed"] = normalized.get("baseline_specific_roles")
            if "latest_listed" not in normalized:
                normalized["latest_listed"] = normalized.get("latest_specific_roles")
            candidates[str(item["company_id"])].append(normalized)

    selected: dict[str, dict[str, Any]] = {}
    for company_id, items in candidates.items():
        # Use the longest observed interval within a comparable population.
        selected[company_id] = sorted(items, key=lambda item: str(item["baseline_at"]))[0]
    return selected


def derive_swot_observations(root: Path = ROOT) -> list[SwotObservation]:
    """Derive neutral, numeric SWOT observations from frozen evidence artifacts."""

    companies, registry = _company_registry(root)
    documentary = _documentary_features(root)
    repository = _repository_features(root)
    hiring = _complete_job_comparisons(root)
    observations: list[SwotObservation] = []

    def add(
        company_id: str,
        feature_id: str,
        raw_value: float,
        statement: str,
        evidence: Sequence[EvidenceRef],
    ) -> None:
        company = registry[company_id]
        feature = FEATURE_BY_ID[feature_id]
        observations.append(
            SwotObservation(
                company_id=company_id,
                company_name=str(company["name"]),
                category=str(company["category"]),
                swot_category=feature.swot_category,
                feature_id=feature_id,
                raw_value=round(float(raw_value), 8),
                statement=statement,
                evidence=tuple(evidence),
            )
        )

    for company in companies:
        company_id = str(company["company_id"])
        docs = documentary.get(company_id)
        if docs:
            ref = EvidenceRef(
                path="evaluation/sueda-delivery-corpus/study-records.jsonl",
                record_ids=docs["record_ids"],
                source_urls=docs["source_urls"],
                note="Frozen study-slice records plus the dated public-voice extension.",
            )
            add(
                company_id,
                "documentary_evidence_depth",
                math.log1p(docs["origin_count"]),
                f"{docs['origin_count']} distinct documentary origin clusters were retained.",
                [ref],
            )
            add(
                company_id,
                "source_diversity",
                docs["source_type_count"],
                f"{docs['source_type_count']} source types were represented in the retained records.",
                [ref],
            )
            add(
                company_id,
                "public_voice_attention",
                math.log1p(docs["voice_origin_count"]),
                f"{docs['voice_origin_count']} distinct public-commentary origins were linked.",
                [ref],
            )

        repo = repository.get(company_id)
        if repo:
            ref = EvidenceRef(
                path="evaluation/cohort-history-v2/signals/series.json",
                record_ids=repo["record_ids"],
                note="Eight complete ISO weeks of observed default-branch commits where available.",
            )
            add(
                company_id,
                "repository_scale",
                math.log1p(repo["mean"]),
                f"Mean observed weekly default-branch commits: {repo['mean']:.2f}.",
                [ref],
            )
            add(
                company_id,
                "repository_growth",
                max(repo["change"], 0.0),
                f"First-half to second-half relative commit change: {repo['change']:+.3f}.",
                [ref],
            )
            add(
                company_id,
                "repository_decline",
                max(-repo["change"], 0.0),
                f"First-half to second-half relative commit change: {repo['change']:+.3f}.",
                [ref],
            )
            add(
                company_id,
                "repository_volatility",
                repo["volatility"],
                f"Weekly commit coefficient of variation: {repo['volatility']:.3f}.",
                [ref],
            )

        jobs = hiring.get(company_id)
        if jobs and jobs.get("baseline_listed") is not None and jobs.get("latest_listed") is not None:
            baseline = float(jobs["baseline_listed"])
            latest = float(jobs["latest_listed"])
            change = _relative_change(baseline, latest)
            ref = EvidenceRef(
                path=str(jobs["source_path"]),
                note=(
                    f"Comparable {jobs['population']} from {jobs['baseline_at']} to {jobs['latest_at']}; "
                    "listing changes do not establish hires."
                ),
            )
            add(
                company_id,
                "hiring_scale",
                math.log1p(latest),
                f"Latest comparable public career population: {int(latest)} listings.",
                [ref],
            )
            add(
                company_id,
                "hiring_growth",
                max(change, 0.0),
                f"Comparable public career population changed from {int(baseline)} to {int(latest)}.",
                [ref],
            )
            add(
                company_id,
                "hiring_contraction",
                max(-change, 0.0),
                f"Comparable public career population changed from {int(baseline)} to {int(latest)}.",
                [ref],
            )

    return sorted(observations, key=lambda item: (item.company_id, item.feature_id))


def _axis_label(loadings: Mapping[str, float]) -> str:
    """Name a component from its strongest negative and positive anchors."""

    negative = sorted(
        (feature_id for feature_id, value in loadings.items() if value < 0),
        key=lambda feature_id: abs(loadings[feature_id]),
        reverse=True,
    )[:2]
    positive = sorted(
        (feature_id for feature_id, value in loadings.items() if value >= 0),
        key=lambda feature_id: abs(loadings[feature_id]),
        reverse=True,
    )[:2]
    negative_label = " + ".join(AXIS_SHORT_NAMES[feature_id] for feature_id in negative)
    positive_label = " + ".join(AXIS_SHORT_NAMES[feature_id] for feature_id in positive)
    return f"{negative_label} ↔ {positive_label}"


def fit_positioning_pca(
    observations: Sequence[SwotObservation],
    *,
    minimum_observed_companies: int = 3,
) -> dict[str, Any]:
    """Fit two principal components and retain company-level explanations."""

    company_meta: dict[str, tuple[str, str]] = {}
    values: dict[str, dict[str, SwotObservation]] = defaultdict(dict)
    for item in observations:
        company_meta[item.company_id] = (item.company_name, item.category)
        values[item.company_id][item.feature_id] = item

    companies = sorted(company_meta)
    feature_ids = [feature.feature_id for feature in FEATURES]
    observed_counts = {
        feature_id: sum(1 for company_id in companies if feature_id in values[company_id])
        for feature_id in feature_ids
    }
    feature_ids = [
        feature_id
        for feature_id in feature_ids
        if observed_counts[feature_id] >= minimum_observed_companies
    ]
    if len(companies) < 3 or len(feature_ids) < 2:
        raise ValueError("PCA requires at least three companies and two sufficiently observed features")

    raw = np.full((len(companies), len(feature_ids)), np.nan, dtype=float)
    for row, company_id in enumerate(companies):
        for column, feature_id in enumerate(feature_ids):
            item = values[company_id].get(feature_id)
            if item:
                raw[row, column] = item.raw_value

    means = np.nanmean(raw, axis=0)
    imputed = np.where(np.isnan(raw), means, raw)
    scales = np.std(imputed, axis=0)
    usable = scales > 1e-12
    raw = raw[:, usable]
    imputed = imputed[:, usable]
    means = means[usable]
    scales = scales[usable]
    feature_ids = [feature_id for feature_id, keep in zip(feature_ids, usable) if keep]
    standardized = (imputed - means) / scales

    covariance = np.cov(standardized, rowvar=False, ddof=0)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    order = np.argsort(eigenvalues)[::-1]
    eigenvalues = eigenvalues[order]
    components = eigenvectors[:, order[:2]].T

    positive_categories = {"strength", "opportunity"}
    for axis in range(2):
        orientation = sum(
            components[axis, index]
            * (1.0 if FEATURE_BY_ID[feature_id].swot_category in positive_categories else -1.0)
            for index, feature_id in enumerate(feature_ids)
        )
        if orientation < 0:
            components[axis] *= -1.0
        elif abs(orientation) < 1e-12:
            strongest = int(np.argmax(np.abs(components[axis])))
            if components[axis, strongest] < 0:
                components[axis] *= -1.0

    scores = standardized @ components.T
    total_variance = float(eigenvalues.sum())
    ratios = [float(value / total_variance) if total_variance else 0.0 for value in eigenvalues[:2]]
    loadings_by_axis = [
        {feature_id: float(components[axis, index]) for index, feature_id in enumerate(feature_ids)}
        for axis in range(2)
    ]

    company_rows: list[dict[str, Any]] = []
    for row, company_id in enumerate(companies):
        company_observations = values[company_id]
        coverage = sum(1 for feature_id in feature_ids if feature_id in company_observations) / len(feature_ids)
        explanations: list[list[dict[str, Any]]] = []
        for axis in range(2):
            contributions = standardized[row] * components[axis]
            ranked = np.argsort(np.abs(contributions))[::-1][:3]
            axis_items: list[dict[str, Any]] = []
            for index in ranked:
                feature_id = feature_ids[int(index)]
                observation = company_observations.get(feature_id)
                axis_items.append(
                    {
                        "feature_id": feature_id,
                        "feature_name": FEATURE_BY_ID[feature_id].name,
                        "swot_category": FEATURE_BY_ID[feature_id].swot_category,
                        "contribution": round(float(contributions[index]), 6),
                        "standardized_value": round(float(standardized[row, index]), 6),
                        "raw_value": None if observation is None else observation.raw_value,
                        "imputed": observation is None,
                        "statement": None if observation is None else observation.statement,
                        "evidence": [] if observation is None else [asdict(ref) for ref in observation.evidence],
                    }
                )
            explanations.append(axis_items)

        x, y = float(scores[row, 0]), float(scores[row, 1])
        company_rows.append(
            {
                "company_id": company_id,
                "company_name": company_meta[company_id][0],
                "category": company_meta[company_id][1],
                "pc1": round(x, 6),
                "pc2": round(y, 6),
                "quadrant": ("high" if x >= 0 else "low") + "_pc1__" + ("high" if y >= 0 else "low") + "_pc2",
                "feature_coverage": round(coverage, 4),
                "top_contributions": {"pc1": explanations[0], "pc2": explanations[1]},
            }
        )

    return {
        "method": {
            "name": "standardized PCA over structured SWOT features",
            "missing_value_policy": "cohort-mean imputation; feature coverage remains visible per company",
            "axis_policy": "axis names are generated from the two largest absolute loadings; no strategic/execution axes are preset",
            "quadrant_policy": "zero-centered PCA scores define four descriptive regions; regions are not ratings",
        },
        "features": [
            {
                **asdict(FEATURE_BY_ID[feature_id]),
                "observed_company_count": observed_counts[feature_id],
                "mean_before_standardization": round(float(means[index]), 8),
                "scale_before_standardization": round(float(scales[index]), 8),
            }
            for index, feature_id in enumerate(feature_ids)
        ],
        "axes": [
            {
                "axis": f"PC{axis + 1}",
                "label": _axis_label(loadings_by_axis[axis]),
                "explained_variance_ratio": round(ratios[axis], 6),
                "loadings": {
                    feature_id: round(value, 6)
                    for feature_id, value in sorted(
                        loadings_by_axis[axis].items(), key=lambda item: abs(item[1]), reverse=True
                    )
                },
            }
            for axis in range(2)
        ],
        "companies": company_rows,
        "limitations": [
            "The cohort contains 18 companies, so the PCA is exploratory and sensitive to feature selection.",
            "Mean imputation keeps companies with incomplete public evidence in the matrix; feature_coverage reports that uncertainty.",
            "Job-list changes describe public listing stocks, not completed hires, headcount, revenue, valuation, or causal growth.",
            "Default-branch commits are one public operational signal and do not measure all engineering activity.",
            "The matrix supports comparison and evidence navigation; it is not an investment recommendation or Gartner rating.",
        ],
    }


def _spread_labels(points: Sequence[dict[str, Any]], low: float, high: float, gap: float) -> dict[str, float]:
    ordered = sorted(points, key=lambda point: point["py"])
    positions: list[float] = []
    for point in ordered:
        positions.append(max(point["py"], low if not positions else positions[-1] + gap))
    if positions and positions[-1] > high:
        shift = positions[-1] - high
        positions = [value - shift for value in positions]
        for index in range(len(positions) - 2, -1, -1):
            positions[index] = min(positions[index], positions[index + 1] - gap)
        if positions[0] < low:
            shift = low - positions[0]
            positions = [value + shift for value in positions]
    return {point["company_id"]: positions[index] for index, point in enumerate(ordered)}


def write_positioning_svg(result: Mapping[str, Any], path: Path) -> Path:
    width, height = 1500, 900
    left, right, top, bottom = 320, 1200, 100, 760
    companies = list(result["companies"])
    xs = [float(item["pc1"]) for item in companies]
    ys = [float(item["pc2"]) for item in companies]
    x_limit = max(max(abs(value) for value in xs) * 1.15, 1.0)
    y_limit = max(max(abs(value) for value in ys) * 1.15, 1.0)

    def sx(value: float) -> float:
        return left + (value + x_limit) / (2 * x_limit) * (right - left)

    def sy(value: float) -> float:
        return bottom - (value + y_limit) / (2 * y_limit) * (bottom - top)

    points = [{**item, "px": sx(float(item["pc1"])), "py": sy(float(item["pc2"]))} for item in companies]
    left_points = [point for point in points if point["px"] < (left + right) / 2]
    right_points = [point for point in points if point["px"] >= (left + right) / 2]
    left_labels = _spread_labels(left_points, top + 18, bottom - 18, 28)
    right_labels = _spread_labels(right_points, top + 18, bottom - 18, 28)

    pc1 = result["axes"][0]
    pc2 = result["axes"][1]
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="1500" height="900" fill="#fbf8f2"/>',
        '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#202124}.title{font-size:28px;font-weight:700}.sub{font-size:14px;fill:#62666d}.axis{font-size:15px;font-weight:700}.label{font-size:12px;font-weight:700}.small{font-size:11px;fill:#62666d}</style>',
        '<text x="70" y="48" class="title">TrendScout AI competitive positioning</text>',
        '<text x="70" y="75" class="sub">Axes discovered by PCA from evidence-grounded SWOT features. Point size and opacity indicate feature coverage.</text>',
        f'<rect x="{left}" y="{top}" width="{(right-left)/2}" height="{(bottom-top)/2}" fill="#f6edf0"/>',
        f'<rect x="{(left+right)/2}" y="{top}" width="{(right-left)/2}" height="{(bottom-top)/2}" fill="#fff6d9"/>',
        f'<rect x="{left}" y="{(top+bottom)/2}" width="{(right-left)/2}" height="{(bottom-top)/2}" fill="#eef4f7"/>',
        f'<rect x="{(left+right)/2}" y="{(top+bottom)/2}" width="{(right-left)/2}" height="{(bottom-top)/2}" fill="#f3f5ee"/>',
        f'<rect x="{left}" y="{top}" width="{right-left}" height="{bottom-top}" fill="none" stroke="#9b9b9b" stroke-width="1"/>',
        f'<line x1="{sx(0):.2f}" y1="{top}" x2="{sx(0):.2f}" y2="{bottom}" stroke="#8c1d40" stroke-width="1.5"/>',
        f'<line x1="{left}" y1="{sy(0):.2f}" x2="{right}" y2="{sy(0):.2f}" stroke="#8c1d40" stroke-width="1.5"/>',
        f'<text x="{(left+right)/2}" y="825" text-anchor="middle" class="axis">PC1: {html.escape(pc1["label"])} ({pc1["explained_variance_ratio"]*100:.1f}% variance)</text>',
        f'<text x="35" y="{(top+bottom)/2}" text-anchor="middle" class="axis" transform="rotate(-90 35 {(top+bottom)/2})">PC2: {html.escape(pc2["label"])} ({pc2["explained_variance_ratio"]*100:.1f}% variance)</text>',
    ]

    colors = {"agent_infrastructure": "#8c1d40", "developer_tools": "#d69d00"}
    for point in points:
        coverage = float(point["feature_coverage"])
        radius = 6 + 7 * coverage
        color = colors.get(str(point["category"]), "#4f6d7a")
        label_y = (left_labels if point in left_points else right_labels)[point["company_id"]]
        label_x = 90 if point in left_points else 1210
        anchor = "start"
        line_x = label_x + 205 if point in left_points else label_x - 10
        lines.extend(
            [
                f'<line x1="{point["px"]:.2f}" y1="{point["py"]:.2f}" x2="{line_x}" y2="{label_y:.2f}" stroke="#b7b0a8" stroke-width="0.8"/>',
                f'<circle cx="{point["px"]:.2f}" cy="{point["py"]:.2f}" r="{radius:.2f}" fill="{color}" fill-opacity="{0.45 + 0.55*coverage:.2f}" stroke="#ffffff" stroke-width="2"><title>{html.escape(point["company_name"])}: PC1 {point["pc1"]:.2f}, PC2 {point["pc2"]:.2f}, coverage {coverage:.0%}</title></circle>',
                f'<text x="{label_x}" y="{label_y+4:.2f}" text-anchor="{anchor}" class="label">{html.escape(point["company_name"])}</text>',
            ]
        )

    lines.extend(
        [
            '<circle cx="620" cy="865" r="7" fill="#8c1d40"/><text x="635" y="869" class="small">Agent infrastructure</text>',
            '<circle cx="785" cy="865" r="7" fill="#d69d00"/><text x="800" y="869" class="small">Developer tools</text>',
            '<text x="1210" y="869" text-anchor="end" class="small">Zero lines are cohort-centered PCA scores, not pass/fail thresholds.</text>',
            "</svg>",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def build_competitive_positioning(root: Path = ROOT, output_dir: Path | None = None) -> dict[str, Any]:
    output_dir = output_dir or root / "evaluation" / "competitive-positioning"
    output_dir.mkdir(parents=True, exist_ok=True)
    observations = derive_swot_observations(root)
    result = fit_positioning_pca(observations)

    inputs = [
        root / "data" / "registry" / "cohort.json",
        root / "evaluation" / "sueda-delivery-corpus" / "study-records.jsonl",
        root / "evaluation" / "sueda-evidence-extension" / "public-voice-records.jsonl",
        root / "evaluation" / "cohort-history-v2" / "signals" / "series.json",
        root / "evaluation" / "cohort-ats-history" / "review.json",
        root / "evaluation" / "cohort-history-followup" / "review.json",
        root / "evaluation" / "remaining-history-discovery" / "review.json",
    ]
    result["input_sha256"] = {
        str(path.relative_to(root)): _sha256(path) for path in inputs if path.exists()
    }
    result["observation_count"] = len(observations)
    result["company_count"] = len(result["companies"])

    observation_path = output_dir / "swot-observations.jsonl"
    observation_path.write_text(
        "".join(json.dumps(item.as_dict(), sort_keys=True, ensure_ascii=True) + "\n" for item in observations),
        encoding="utf-8",
    )
    (output_dir / "positioning.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )

    with (output_dir / "positioning.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["company_id", "company_name", "category", "pc1", "pc2", "quadrant", "feature_coverage"],
        )
        writer.writeheader()
        for item in result["companies"]:
            writer.writerow({key: item[key] for key in writer.fieldnames})

    write_positioning_svg(result, output_dir / "competitive-positioning.svg")
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "check"), nargs="?", default="build")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    result = build_competitive_positioning(args.root.resolve(), args.out)
    if args.command == "check":
        assert result["company_count"] >= 15
        assert len(result["axes"]) == 2
        assert all(item["top_contributions"]["pc1"] for item in result["companies"])
    print(
        json.dumps(
            {
                "companies": result["company_count"],
                "observations": result["observation_count"],
                "pc1": result["axes"][0],
                "pc2": result["axes"][1],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
