
import unittest

from workloads import (
    generate_workload,
    generate_all_workloads,
    SCENARIOS
)


class TestWorkloads(unittest.TestCase):

    def test_process_count(self):
        for scenario in SCENARIOS:
            processes = generate_workload(
                scenario, 50
            )
            self.assertEqual(len(processes), 50)

    def test_reproducibility(self):
        first = generate_workload(
            "heterogeneous", 50, seed=42
        )

        second = generate_workload(
            "heterogeneous", 50, seed=42
        )

        self.assertEqual(first, second)

    def test_different_seeds(self):
        first = generate_workload(
            "heterogeneous", 50, seed=42
        )

        second = generate_workload(
            "heterogeneous", 50, seed=43
        )

        self.assertNotEqual(first, second)

    def test_homogeneous(self):
        processes = generate_workload(
            "homogeneous", 100
        )

        for _, arrival, burst in processes:
            self.assertTrue(8 <= burst <= 12)
            self.assertEqual(arrival, 0)

    def test_bimodal(self):
        processes = generate_workload(
            "bimodal", 100
        )

        for _, _, burst in processes:
            self.assertTrue(
                1 <= burst <= 5
                or 30 <= burst <= 50
            )

    def test_staggered(self):
        processes = generate_workload(
            "staggered", 50
        )

        arrivals = [
            p[1] for p in processes
        ]

        self.assertEqual(
            arrivals, sorted(arrivals)
        )

        self.assertGreater(arrivals[-1], 0)

    def test_saturation(self):
        processes = generate_workload(
            "saturation", 100
        )

        for _, arrival, burst in processes:
            self.assertTrue(20 <= burst <= 60)
            self.assertEqual(arrival, 0)

    def test_all_workloads(self):
        workloads = generate_all_workloads()

        self.assertEqual(len(workloads), 5)

    def test_invalid_scenario(self):
        with self.assertRaises(ValueError):
            generate_workload("invalid")

    def test_invalid_count(self):
        with self.assertRaises(ValueError):
            generate_workload("homogeneous", 0)


if __name__ == "__main__":
    unittest.main()
