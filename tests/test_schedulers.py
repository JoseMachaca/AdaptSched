
from schedulers import fcfs, sjf, round_robin, adaptsched

processes = [
    ("P1", 0, 4),
    ("P2", 0, 12),
    ("P3", 0, 6),
    ("P4", 0, 18),
    ("P5", 0, 8)
]

algorithms = {
    "FCFS": fcfs(processes),
    "SJF": sjf(processes),
    "Round Robin": round_robin(processes),
    "AdaptSched": adaptsched(processes)
}

for name, timeline in algorithms.items():
    print(f"\n--- {name} ---")

    for pid, start, end in timeline:
        print(f"{pid}: {start} -> {end}")
