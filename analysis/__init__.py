"""Evidence-grounded analyses built on frozen TrendScout artifacts."""

from analysis.competitive_positioning import (
    build_competitive_positioning,
    derive_swot_observations,
    fit_positioning_pca,
)

__all__ = [
    "build_competitive_positioning",
    "derive_swot_observations",
    "fit_positioning_pca",
]
