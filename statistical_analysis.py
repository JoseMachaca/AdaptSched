
from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import wilcoxon, rankdata, t


BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
STATISTICS_DIR = RESULTS_DIR / "statistics"

ALPHA = 0.05

BASELINES = [
    "RR_Q2",
    "RR_Q4",
    "RR_Q8",
    "RR_Q10"
]

METRICS = [
    "avg_waiting",
    "avg_turnaround",
    "avg_response",
    "context_switches"
]


def confidence_interval(values, confidence=0.95):

    values = np.asarray(values, dtype=float)

    n = len(values)
    mean = np.mean(values)

    if n < 2:
        return np.nan, np.nan

    std = np.std(values, ddof=1)

    margin = (
        t.ppf((1 + confidence) / 2, n - 1)
        * std / np.sqrt(n)
    )

    return mean - margin, mean + margin


def rank_biserial_effect(differences):

    differences = np.asarray(
        differences, dtype=float
    )

    differences = differences[differences != 0]

    if len(differences) == 0:
        return 0.0

    ranks = rankdata(np.abs(differences))

    positive = ranks[differences > 0].sum()
    negative = ranks[differences < 0].sum()

    return (
        (positive - negative)
        / (positive + negative)
    )


def classify_effect(effect):

    magnitude = abs(effect)

    if magnitude < 0.1:
        return "Despreciable"

    if magnitude < 0.3:
        return "Pequeno"

    if magnitude < 0.5:
        return "Moderado"

    return "Grande"


def holm_correction(p_values):

    p_values = np.asarray(
        p_values, dtype=float
    )

    n = len(p_values)

    order = np.argsort(p_values)

    adjusted = np.empty(n)

    previous = 0.0

    for i, index in enumerate(order):

        value = (n - i) * p_values[index]

        previous = max(previous, value)

        adjusted[index] = min(previous, 1.0)

    return adjusted


def compare_paired(
    group,
    baseline,
    metric
):

    paired = group.pivot(
        index="seed",
        columns="algorithm",
        values=metric
    )

    paired = paired[
        [baseline, "AdaptSched"]
    ].dropna()

    if len(paired) < 2:
        raise ValueError(
            "Datos pareados insuficientes"
        )

    original = paired[baseline].to_numpy()

    proposed = paired["AdaptSched"].to_numpy()

    differences = original - proposed

    if np.all(differences == 0):

        statistic = 0.0
        p_value = 1.0

    else:

        result = wilcoxon(
            differences,
            alternative="two-sided"
        )

        statistic = float(result.statistic)
        p_value = float(result.pvalue)

    effect = rank_biserial_effect(differences)

    ci_low, ci_high = confidence_interval(
        differences
    )

    baseline_mean = np.mean(original)
    proposed_mean = np.mean(proposed)

    improvement = (
        (baseline_mean - proposed_mean)
        / baseline_mean * 100
        if baseline_mean != 0
        else np.nan
    )

    return {
        "baseline": baseline,
        "metric": metric,
        "n_pairs": len(paired),
        "baseline_mean": baseline_mean,
        "adaptsched_mean": proposed_mean,
        "baseline_std": np.std(original, ddof=1),
        "adaptsched_std": np.std(proposed, ddof=1),
        "mean_difference": np.mean(differences),
        "ci95_low": ci_low,
        "ci95_high": ci_high,
        "improvement_pct": improvement,
        "wilcoxon_statistic": statistic,
        "p_value": p_value,
        "effect_size": effect,
        "effect_magnitude": classify_effect(effect)
    }


def analyze_results(df):

    records = []

    groups = df.groupby(
        ["scenario", "n_processes"]
    )

    for (scenario, n_processes), group in groups:

        for baseline in BASELINES:

            for metric in METRICS:

                comparison = compare_paired(
                    group,
                    baseline,
                    metric
                )

                records.append({
                    "scenario": scenario,
                    "n_processes": n_processes,
                    **comparison
                })

    results = pd.DataFrame(records)

    results["p_adjusted"] = holm_correction(
        results["p_value"].to_numpy()
    )

    results["significant"] = (
        results["p_adjusted"] < ALPHA
    )

    results["conclusion"] = np.select(
        [
            results["significant"]
            & (results["effect_size"] > 0),

            results["significant"]
            & (results["effect_size"] < 0)
        ],
        [
            "Favorece AdaptSched",
            "Favorece referencia"
        ],
        default="No significativo"
    )

    return results


def generate_descriptive_statistics(df):

    summary = df.groupby(
        ["scenario", "n_processes", "algorithm"]
    )[METRICS].agg([
        "mean",
        "std",
        "median",
        "min",
        "max"
    ])

    summary.columns = [
        f"{metric}_{stat}"
        for metric, stat in summary.columns
    ]

    return summary.reset_index()


def print_summary(results):

    print("\n" + "=" * 65)
    print("ANALISIS ESTADISTICO - ADAPTSCHED")
    print("=" * 65)

    print(
        f"\nComparaciones: {len(results)}"
    )

    print(
        f"Significativas: "
        f"{results['significant'].sum()}"
    )

    print("\nRESULTADOS POR METRICA")

    summary = pd.crosstab(
        results["metric"],
        results["conclusion"]
    )

    print(summary.to_string())

    print("\nCOMPARACION PRINCIPAL: RR_Q4")

    primary = results[
        results["baseline"] == "RR_Q4"
    ]

    summary = primary.groupby(
        "metric"
    )["improvement_pct"].mean()

    print(summary.round(2).to_string())

    print("\nPositivo: reduccion del indicador.")
    print("Negativo: incremento del indicador.")


def run_statistical_analysis():

    path = RESULTS_DIR / "experimental_results.csv"

    if not path.exists():
        raise FileNotFoundError(
            "Ejecuta experiments.py primero."
        )

    df = pd.read_csv(path)

    STATISTICS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    descriptive = generate_descriptive_statistics(df)

    results = analyze_results(df)

    descriptive.to_csv(
        STATISTICS_DIR / "descriptive_statistics.csv",
        index=False
    )

    results.to_csv(
        STATISTICS_DIR / "paired_comparisons.csv",
        index=False
    )

    primary = results[
        results["baseline"] == "RR_Q4"
    ]

    primary.to_csv(
        STATISTICS_DIR / "adaptsched_vs_rr4.csv",
        index=False
    )

    print_summary(results)

    print("\nArchivos estadisticos generados.")

    return results


if __name__ == "__main__":
    run_statistical_analysis()
