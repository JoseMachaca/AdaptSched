
import random


SCENARIOS = (
    "homogeneous",
    "heterogeneous",
    "bimodal",
    "staggered",
    "saturation"
)


def generate_workload(
    scenario,
    n_processes=50,
    seed=42
):
    if n_processes <= 0:
        raise ValueError(
            "La cantidad de procesos debe ser positiva"
        )

    if scenario not in SCENARIOS:
        raise ValueError(
            f"Escenario desconocido: {scenario}"
        )

    rng = random.Random(seed)

    processes = []
    arrival = 0

    for i in range(n_processes):

        pid = f"P{i + 1}"

        if scenario == "homogeneous":
            burst = rng.randint(8, 12)

        elif scenario == "heterogeneous":
            burst = rng.randint(1, 50)

        elif scenario == "bimodal":
            if rng.random() < 0.5:
                burst = rng.randint(1, 5)
            else:
                burst = rng.randint(30, 50)

        elif scenario == "staggered":
            burst = rng.randint(1, 50)

            if i > 0:
                arrival += rng.randint(1, 5)

        elif scenario == "saturation":
            burst = rng.randint(20, 60)

        processes.append(
            (pid, arrival, burst)
        )

    return processes


def generate_all_workloads(
    n_processes=50,
    seed=42
):
    return {
        scenario: generate_workload(
            scenario,
            n_processes,
            seed
        )
        for scenario in SCENARIOS
    }
