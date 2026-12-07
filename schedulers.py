
from collections import deque
from statistics import median
from math import ceil


def fcfs(processes):
    timeline = []
    t = 0

    for pid, arrival, burst in sorted(
        processes, key=lambda p: p[1]
    ):
        t = max(t, arrival)
        timeline.append((pid, t, t + burst))
        t += burst

    return timeline


def sjf(processes):
    pending = sorted(processes, key=lambda p: p[1])
    ready = []
    timeline = []
    t = 0

    while pending or ready:

        if not ready and pending:
            t = max(t, pending[0][1])

        while pending and pending[0][1] <= t:
            ready.append(pending.pop(0))

        ready.sort(key=lambda p: p[2])
        pid, arrival, burst = ready.pop(0)

        timeline.append((pid, t, t + burst))
        t += burst

    return timeline


def _simulate_rr(processes, quantum_policy):
    pending = deque(
        sorted(processes, key=lambda p: p[1])
    )

    remaining = {
        pid: burst
        for pid, arrival, burst in processes
    }

    ready = deque()
    timeline = []
    t = 0

    while pending or ready:

        if not ready and pending:
            t = max(t, pending[0][1])

        while pending and pending[0][1] <= t:
            ready.append(pending.popleft()[0])

        quantum = quantum_policy(ready, remaining)

        pid = ready.popleft()
        duration = min(quantum, remaining[pid])

        timeline.append((pid, t, t + duration))

        t += duration
        remaining[pid] -= duration

        while pending and pending[0][1] <= t:
            ready.append(pending.popleft()[0])

        if remaining[pid] > 0:
            ready.append(pid)

    return timeline


def round_robin(processes, quantum=4):

    if quantum <= 0:
        raise ValueError("El quantum debe ser positivo")

    return _simulate_rr(
        processes,
        lambda ready, remaining: quantum
    )


def adaptsched(processes, q_min=2, q_max=10):

    if not 0 < q_min <= q_max:
        raise ValueError("Limites de quantum invalidos")

    def adaptive_policy(ready, remaining):

        bursts = [remaining[pid] for pid in ready]

        quantum = ceil(median(bursts))

        return max(q_min, min(q_max, quantum))

    return _simulate_rr(processes, adaptive_policy)
