
import unittest

from metrics import calculate_metrics
from schedulers import fcfs, round_robin, adaptsched


class TestMetrics(unittest.TestCase):

    def setUp(self):
        self.processes = [
            ("P1", 0, 4),
            ("P2", 0, 6)
        ]

    def test_fcfs(self):
        timeline = fcfs(self.processes)
        metrics = calculate_metrics(
            self.processes, timeline
        )

        self.assertEqual(metrics["avg_waiting"], 2)
        self.assertEqual(metrics["avg_turnaround"], 7)
        self.assertEqual(metrics["avg_response"], 2)
        self.assertEqual(metrics["context_switches"], 1)
        self.assertEqual(metrics["total_time"], 10)
        self.assertEqual(metrics["cpu_utilization"], 100)

    def test_round_robin(self):
        timeline = round_robin(
            self.processes, quantum=2
        )

        metrics = calculate_metrics(
            self.processes, timeline
        )

        self.assertEqual(metrics["avg_waiting"], 3)
        self.assertEqual(metrics["avg_response"], 1)
        self.assertEqual(metrics["context_switches"], 3)

    def test_adaptsched(self):
        timeline = adaptsched(self.processes)
        metrics = calculate_metrics(
            self.processes, timeline
        )

        self.assertEqual(metrics["total_time"], 10)
        self.assertEqual(metrics["cpu_utilization"], 100)

    def test_idle_cpu(self):
        processes = [
            ("P1", 0, 2),
            ("P2", 4, 2)
        ]

        metrics = calculate_metrics(
            processes, fcfs(processes)
        )

        self.assertAlmostEqual(
            metrics["cpu_utilization"], 66.6667, places=3
        )


if __name__ == "__main__":
    unittest.main()
