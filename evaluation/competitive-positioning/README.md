# Evidence-grounded competitive positioning

This directory answers the instructor feedback asking for two principal
dimensions discovered from the SWOT evidence and a traceable 2D positioning
matrix. It is inspired by the comparative readability of quadrant charts, but
it is **not** a Gartner rating and does not reuse Gartner labels.

## Reproduce

```bash
python -m analysis build
python -m analysis check
```

The build hashes every frozen input, derives the observations, standardizes the
feature table, mean-imputes unavailable public observations, fits PCA, and
writes the same four artifacts on every replay:

- `swot-observations.jsonl`: 131 structured observations with statements,
  record identifiers, repository paths, and public URLs where available;
- `positioning.json`: features, PCA loadings, explained variance, coordinates,
  feature coverage, and the three largest per-company contributions to each
  component;
- `positioning.csv`: compact coordinates for independent checking;
- `competitive-positioning.svg`: publication-ready matrix.

## Features

The ten features are deliberately measurable and neutral. Strength-side
observations cover documentary depth, source diversity, repository activity,
and public hiring scale. Opportunity-side observations cover repository and
hiring growth plus public-voice attention. Weakness/threat observations cover
repository volatility, repository decline, and hiring contraction. A missing
public observation is never converted to a zero or called a company weakness.

Complete official career-board populations are used for job comparisons. Job
listing changes describe listing stocks, not hires. Repository features use the
eight complete observed ISO weeks and therefore describe the registered public
repositories, not all engineering activity.

## Discovered dimensions

The two components explain **45.69%** of standardized feature variance:

| Component | Data-derived polarity | Variance |
|---|---|---:|
| PC1 | public voice + hiring contraction ↔ documentary depth + hiring growth | 25.03% |
| PC2 | repository decline + repository volatility ↔ repository activity + repository growth | 20.66% |

The arrow is important: the left-hand feature group has negative loading and
the right-hand group has positive loading. Scores are cohort-centered. A point
to the right or above zero is not automatically “better”; it only means the
company aligns more strongly with the positive-loading evidence pattern in
this frozen cohort.

## Explanation contract

Every company row in `positioning.json` contains:

1. its PC1 and PC2 score;
2. the fraction of the ten features observed from public evidence;
3. the three features contributing most strongly to each coordinate;
4. the raw statement behind each observed feature; and
5. the evidence file, record IDs, and source URLs supporting that statement.

The Streamlit interface exposes this explanation contract beneath the matrix.

## Limitations

- Eighteen companies are enough for an exploratory visualization, not a stable
  market taxonomy.
- Feature selection and transformations affect PCA loadings.
- Mean imputation retains companies with incomplete public evidence; point size,
  opacity, and `feature_coverage` expose that uncertainty.
- Commit and job-list signals are proxies and must not be interpreted as
  revenue, valuation, headcount, or investment quality.
- The chart supports evidence navigation and comparison, not ranking or
  investment advice.

