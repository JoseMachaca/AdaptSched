
from statistics import mean


def calculate_metrics(processes, timeline):

    if not processes or not timeline:
        raise ValueError("No existen procesos para evaluar")

    first_start = {}
    completion = {}

    for pid, start, end in timeline:
        if pid not in first_start:
            first_start[pid] = start

        completion[pid] = end

    waiting_times = []
    turnaround_times = []
    response_times = []

    for pid, arrival, burst in processes:

        turnaround = completion[pid] - arrival
        waiting = turnaround - burst
        response = first_start[pid] - arrival

        turnaround_times.append(turnaround)
        waiting_times.append(waiting)
        response_times.append(response)

    context_switches = sum(
        1
        for previous, current in zip(timeline, timeline[1:])
        if previous[0] != current[0]
        and previous[2] == current[1]
    )

    total_time = (
        timeline[-1][2]
        - min(p[1] for p in processes)
    )

    busy_time = sum(
        end - start
        for _, start, end in timeline
    )

    return {
        "avg_waiting": mean(waiting_times),
        "avg_turnaround": mean(turnaround_times),
        "avg_response": mean(response_times),
        "context_switches": context_switches,
        "throughput": len(processes) / total_time,
        "cpu_utilization": busy_time / total_time * 100,
        "total_time": total_time
    }
