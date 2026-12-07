
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from schedulers import round_robin, adaptsched


BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = RESULTS_DIR / "figures"

ALGORITHMS = [
    "FCFS",
    "SJF",
    "RR_Q2",
    "RR_Q4",
    "RR_Q8",
    "RR_Q10",
    "AdaptSched"
]

SCENARIOS = {
    "homogeneous": "Homogéneo",
    "heterogeneous": "Heterogéneo",
    "bimodal": "Bimodal",
    "staggered": "Escalonado",
    "saturation": "Saturación"
}

COLORS = [
    "#64748b",
    "#94a3b8",
    "#93c5fd",
    "#60a5fa",
    "#3b82f6",
    "#1d4ed8",
    "#059669"
]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 150,
    "savefig.dpi": 300
})


def save_figure(fig, filename):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    path = FIGURES_DIR / filename

    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")

    plt.close(fig)

    print(f"Figura generada: {path.name}")

    return path


def plot_comparison(df, metric, ylabel, filename):

    table = df.pivot_table(
        index="scenario",
        columns="algorithm",
        values=metric,
        aggfunc="mean"
    )

    table = table.reindex(
        index=list(SCENARIOS),
        columns=ALGORITHMS
    )

    table.index = [
        SCENARIOS[s] for s in table.index
    ]

    ax = table.plot(
        kind="bar",
        figsize=(12, 6),
        color=COLORS,
        width=0.85
    )

    ax.set_xlabel("Escenario experimental")
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", rotation=0)

    ax.legend(
        title="Algoritmo",
        ncol=4,
        fontsize=8
    )

    ax.grid(axis="y", alpha=0.25)

    return save_figure(ax.figure, filename)


def plot_scalability(df):

    data = df.groupby(
        ["n_processes", "algorithm"]
    )["avg_waiting"].mean().unstack()

    fig, ax = plt.subplots(figsize=(10, 6))

    for algorithm, color in zip(ALGORITHMS, COLORS):

        ax.plot(
            data.index,
            data[algorithm],
            marker="o",
            color=color,
            label=algorithm,
            linewidth=2.5 if algorithm == "AdaptSched" else 1.5
        )

    ax.set_xlabel("Cantidad de procesos")
    ax.set_ylabel("Tiempo promedio de espera")
    ax.set_xticks(data.index)
    ax.legend()
    ax.grid(alpha=0.25)

    return save_figure(
        fig, "05_scalability.png"
    )


def plot_boxplot(df):

    subset = df[
        (df["scenario"] == "heterogeneous")
        & (df["n_processes"] == 100)
    ]

    values = [
        subset.loc[
            subset["algorithm"] == algorithm,
            "avg_waiting"
        ].to_numpy()
        for algorithm in ALGORITHMS
    ]

    fig, ax = plt.subplots(figsize=(10, 6))

    boxes = ax.boxplot(
        values,
        patch_artist=True
    )

    for box, color in zip(boxes["boxes"], COLORS):
        box.set_facecolor(color)
        box.set_alpha(0.75)

    ax.set_xticks(range(1, len(ALGORITHMS) + 1))
    ax.set_xticklabels(ALGORITHMS, rotation=15)

    ax.set_ylabel("Tiempo promedio de espera")
    ax.set_title("Carga heterogénea: 100 procesos")
    ax.grid(axis="y", alpha=0.25)

    return save_figure(
        fig, "06_boxplot.png"
    )


def plot_heatmap(df):

    grouped = df.groupby(
        ["scenario", "n_processes", "algorithm"]
    )["context_switches"].mean().unstack()

    baseline = grouped["RR_Q4"].replace(0, np.nan)

    reduction = (
        (baseline - grouped["AdaptSched"])
        / baseline * 100
    )

    matrix = reduction.unstack().reindex(
        list(SCENARIOS)
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    image = ax.imshow(
        matrix.values,
        cmap="RdYlGn",
        aspect="auto",
        vmin=-100,
        vmax=100
    )

    ax.set_xticks(range(len(matrix.columns)))
    ax.set_xticklabels(matrix.columns)

    ax.set_yticks(range(len(matrix.index)))
    ax.set_yticklabels([
        SCENARIOS[s] for s in matrix.index
    ])

    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):

            value = matrix.iloc[i, j]

            ax.text(
                j, i,
                f"{value:.1f}%" if pd.notna(value) else "N/A",
                ha="center",
                va="center",
                fontsize=9
            )

    ax.set_xlabel("Cantidad de procesos")

    fig.colorbar(
        image,
        ax=ax,
        label="Reducción de cambios de contexto (%)"
    )

    return save_figure(
        fig, "07_heatmap.png"
    )


def plot_gantt():

    processes = [
        ("P1", 0, 4),
        ("P2", 0, 12),
        ("P3", 0, 6),
        ("P4", 0, 18),
        ("P5", 0, 8)
    ]

    timelines = {
        "Round Robin (Q=4)": round_robin(
            processes, quantum=4
        ),
        "AdaptSched": adaptsched(processes)
    }

    process_colors = {
        pid: plt.get_cmap("tab10")(i)
        for i, (pid, _, _) in enumerate(processes)
    }

    fig, ax = plt.subplots(figsize=(12, 4))

    for row, (name, timeline) in enumerate(
        timelines.items()
    ):

        for pid, start, end in timeline:

            ax.barh(
                row,
                end - start,
                left=start,
                height=0.55,
                color=process_colors[pid],
                edgecolor="white"
            )

            ax.text(
                (start + end) / 2,
                row,
                pid,
                ha="center",
                va="center",
                fontsize=8,
                color="white"
            )

    ax.set_yticks(range(len(timelines)))
    ax.set_yticklabels(list(timelines))
    ax.invert_yaxis()

    ax.set_xlabel("Unidades de tiempo")
    ax.grid(axis="x", alpha=0.2)

    return save_figure(
        fig, "08_gantt.png"
    )


def generate_all_figures():

    path = RESULTS_DIR / "experimental_results.csv"

    if not path.exists():
        raise FileNotFoundError(
            "Ejecuta experiments.py primero."
        )

    df = pd.read_csv(path)

    plot_comparison(
        df,
        "avg_waiting",
        "Tiempo promedio de espera",
        "01_waiting_time.png"
    )

    plot_comparison(
        df,
        "avg_response",
        "Tiempo promedio de respuesta",
        "02_response_time.png"
    )

    plot_comparison(
        df,
        "avg_turnaround",
        "Tiempo promedio de retorno",
        "03_turnaround_time.png"
    )

    plot_comparison(
        df,
        "context_switches",
        "Cambios de contexto",
        "04_context_switches.png"
    )

    plot_scalability(df)
    plot_boxplot(df)
    plot_heatmap(df)
    plot_gantt()

    print("\nTodas las figuras fueron generadas.")


if __name__ == "__main__":
    generate_all_figures()
