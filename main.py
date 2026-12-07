from pathlib import Path
from statistical_analysis import run_statistical_analysis

import pandas as pd

from schedulers import (
    fcfs,
    sjf,
    round_robin,
    adaptsched
)

from metrics import calculate_metrics
from workloads import generate_workload, SCENARIOS
from experiments import run_experiments, save_results
from visualization import generate_all_figures


RESULTS_DIR = Path(__file__).resolve().parent / "results"


def show_header():

    print("\n" + "=" * 65)
    print("                    ADAPTSCHED")
    print("     Adaptive CPU Scheduling Experimental System")
    print("                  Version 1.0.0")
    print("=" * 65)


def show_menu():

    print("""
    [1] Simulacion de ejemplo
    [2] Simulacion personalizada
    [3] Ejecutar experimentos completos
    [4] Generar graficos cientificos
    [5] Consultar resultados experimentales
    [6] Ejecutar flujo experimental completo
    [7] Ejecutar analisis estadistico
    [0] Salir
    """)


def compare_algorithms(processes):

    algorithms = {
        "FCFS": fcfs(processes),
        "SJF": sjf(processes),
        "RR_Q2": round_robin(processes, 2),
        "RR_Q4": round_robin(processes, 4),
        "RR_Q8": round_robin(processes, 8),
        "RR_Q10": round_robin(processes, 10),
        "AdaptSched": adaptsched(processes)
    }

    records = []

    for name, timeline in algorithms.items():

        metrics = calculate_metrics(
            processes,
            timeline
        )

        records.append({
            "algorithm": name,
            **metrics
        })

    return pd.DataFrame(records)


def show_comparison(df):

    columns = {
        "algorithm": "Algoritmo",
        "avg_waiting": "Espera",
        "avg_turnaround": "Retorno",
        "avg_response": "Respuesta",
        "context_switches": "Cambios",
        "throughput": "Throughput",
        "cpu_utilization": "CPU (%)"
    }

    table = df[list(columns)].rename(
        columns=columns
    )

    print("\nRESULTADOS COMPARATIVOS")
    print("-" * 65)

    print(
        table.round(4).to_string(index=False)
    )


def show_improvement(df):

    indexed = df.set_index("algorithm")

    baseline = indexed.loc["RR_Q4"]
    proposed = indexed.loc["AdaptSched"]

    metrics = {
        "avg_waiting": "Tiempo de espera",
        "avg_turnaround": "Tiempo de retorno",
        "avg_response": "Tiempo de respuesta",
        "context_switches": "Cambios de contexto"
    }

    print("\nADAPTSCHED VS ROUND ROBIN (Q=4)")
    print("-" * 65)

    for metric, label in metrics.items():

        original = baseline[metric]
        current = proposed[metric]

        if original == 0:
            print(f"{label}: N/A")
            continue

        improvement = (
            (original - current)
            / original * 100
        )

        print(
            f"{label:25}: "
            f"{improvement:+.2f}%"
        )

    print("\nPositivo: reduccion del indicador.")
    print("Negativo: incremento del indicador.")


def example_simulation():

    processes = [
        ("P1", 0, 4),
        ("P2", 0, 12),
        ("P3", 0, 6),
        ("P4", 0, 18),
        ("P5", 0, 8)
    ]

    print("\nPROCESOS DE EJEMPLO")

    print(
        pd.DataFrame(
            processes,
            columns=["PID", "Llegada", "Rafaga"]
        ).to_string(index=False)
    )

    df = compare_algorithms(processes)

    show_comparison(df)
    show_improvement(df)


def custom_simulation():

    print("\nESCENARIOS DISPONIBLES")

    for i, scenario in enumerate(
        SCENARIOS, start=1
    ):
        print(f"[{i}] {scenario}")

    option = int(input("\nEscenario: "))

    if not 1 <= option <= len(SCENARIOS):
        raise ValueError("Escenario invalido")

    scenario = SCENARIOS[option - 1]

    n_processes = int(
        input("Cantidad de procesos: ")
    )

    seed = int(
        input("Semilla aleatoria: ")
    )

    processes = generate_workload(
        scenario,
        n_processes,
        seed
    )

    df = compare_algorithms(processes)

    show_comparison(df)
    show_improvement(df)


def execute_experiments():

    print("\nIniciando experimentos...")

    df = run_experiments()

    save_results(df)

    print("\nExperimentos completados.")

    return df


def consult_results():

    path = RESULTS_DIR / "experimental_results.csv"

    if not path.exists():

        print(
            "\nNo existen resultados. "
            "Ejecuta primero los experimentos."
        )

        return

    df = pd.read_csv(path)

    print(f"\nTotal de registros: {len(df)}")

    metrics = [
        "avg_waiting",
        "avg_turnaround",
        "avg_response",
        "context_switches",
        "execution_time_ms"
    ]

    summary = df.groupby(
        "algorithm"
    )[metrics].mean()

    print("\nPROMEDIOS GENERALES")

    print(summary.round(4).to_string())

    show_improvement(
        summary.reset_index()
    )


def complete_pipeline():

    execute_experiments()

    generate_all_figures()

    run_statistical_analysis()

    consult_results()

    print("\nFlujo experimental finalizado.")


def main():

    actions = {
        "1": example_simulation,
        "2": custom_simulation,
        "3": execute_experiments,
        "4": generate_all_figures,
        "5": consult_results,
        "6": complete_pipeline,
        "7": run_statistical_analysis
    }

    while True:

        show_header()
        show_menu()

        option = input(
            "Selecciona una opcion: "
        ).strip()

        if option == "0":

            print("\nGracias por utilizar AdaptSched.")
            break

        action = actions.get(option)

        if action is None:

            print("\nOpcion invalida.")

        else:

            try:
                action()

            except (
                ValueError,
                FileNotFoundError
            ) as error:

                print(f"\nError: {error}")

            except KeyboardInterrupt:

                print("\nOperacion cancelada.")

        input("\nPresiona ENTER para continuar...")


if __name__ == "__main__":
    main()
