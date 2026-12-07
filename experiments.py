from pathlib import Path
from functools import partial
from time import perf_counter

import pandas as pd

from schedulers import (
    fcfs,
    sjf,
    round_robin,
    adaptsched
)
from workloads import generate_workload, SCENARIOS
from metrics import calculate_metrics


RESULTS_DIR = Path(__file__).resolve().parent / "results"

PROCESS_COUNTS = (10, 50, 100, 200)
REPETITIONS = 30

ALGORITHMS = {
    "FCFS": fcfs,
    "SJF": sjf,
    "RR_Q2": partial(round_robin, quantum=2),
    "RR_Q4": partial(round_robin, quantum=4),
    "RR_Q8": partial(round_robin, quantum=8),
    "RR_Q10": partial(round_robin, quantum=10),
    "AdaptSched": partial(
        adaptsched, q_min=2, q_max=10
    )
}


def run_experiments(
    scenarios=SCENARIOS,
    process_counts=PROCESS_COUNTS,
    repetitions=REPETITIONS,
    verbose=True
):
    records = []

    total = (
        len(scenarios)
        * len(process_counts)
        * repetitions
        * len(ALGORITHMS)
    )

    completed = 0
    start_time = perf_counter()

    for scenario in scenarios:

        for n_processes in process_counts:

            for seed in range(repetitions):

                processes = generate_workload(
                    scenario=scenario,
                    n_processes=n_processes,
                    seed=seed
                )

                for name, scheduler in ALGORITHMS.items():

                    start = perf_counter()

                    timeline = scheduler(processes)

                    execution_time = (
                        perf_counter() - start
                    ) * 1000

                    metrics = calculate_metrics(
                        processes,
                        timeline
                    )

                    records.append({
                        "scenario": scenario,
                        "n_processes": n_processes,
                        "seed": seed,
                        "algorithm": name,
                        "execution_time_ms": execution_time,
                        **metrics
                    })

                    completed += 1

            if verbose:
                progress = completed / total * 100

                print(
                    f"[{progress:6.2f}%] "
                    f"{scenario} | "
                    f"Procesos: {n_processes} | "
                    f"{completed}/{total}"
                )

    df = pd.DataFrame(records)

    elapsed = perf_counter() - start_time

    if verbose:
        print(f"\nSimulaciones: {len(df)}")
        print(f"Tiempo total: {elapsed:.2f} segundos")

    return df


def save_results(df, output_dir=RESULTS_DIR):

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    raw_path = output_dir / "experimental_results.csv"

    df.to_csv(raw_path, index=False)

    metrics_columns = [
        "avg_waiting",
        "avg_turnaround",
        "avg_response",
        "context_switches",
        "throughput",
        "cpu_utilization",
        "total_time",
        "execution_time_ms"
    ]

    summary = (
        df.groupby(
            ["scenario", "n_processes", "algorithm"]
        )[metrics_columns]
        .agg(["mean", "std"])
    )

    summary.columns = [
        f"{metric}_{stat}"
        for metric, stat in summary.columns
    ]

    summary = summary.reset_index()

    summary_path = output_dir / "summary_results.csv"

    summary.to_csv(summary_path, index=False)

    print(f"\nResultados: {raw_path}")
    print(f"Resumen: {summary_path}")

    return summary


if __name__ == "__main__":

    results = run_experiments()

    summary = save_results(results)

    print("\nExperimentos finalizados correctamente.")
