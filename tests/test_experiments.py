import unittest
import tempfile
from pathlib import Path

from experiments import (
    run_experiments,
    save_results,
    ALGORITHMS
)


class TestExperiments(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.results = run_experiments(
            scenarios=("homogeneous",),
            process_counts=(10,),
            repetitions=2,
            verbose=False
        )

    def test_number_of_results(self):

        expected = 1 * 1 * 2 * len(ALGORITHMS)

        self.assertEqual(
            len(self.results), expected
        )

    def test_no_missing_values(self):

        self.assertFalse(
            self.results.isnull().any().any()
        )

    def test_non_negative_metrics(self):

        columns = [
            "avg_waiting",
            "avg_turnaround",
            "avg_response",
            "context_switches"
        ]

        for column in columns:
            self.assertTrue(
                (self.results[column] >= 0).all()
            )

    def test_cpu_utilization(self):

        utilization = self.results["cpu_utilization"]

        self.assertTrue(
            utilization.between(0, 100).all()
        )

    def test_unique_experiments(self):

        duplicates = self.results.duplicated(
            subset=[
                "scenario",
                "n_processes",
                "seed",
                "algorithm"
            ]
        )

        self.assertFalse(duplicates.any())

    def test_save_results(self):

        with tempfile.TemporaryDirectory() as tmp:

            save_results(self.results, tmp)

            self.assertTrue(
                (Path(tmp) / "experimental_results.csv")
                .exists()
            )

            self.assertTrue(
                (Path(tmp) / "summary_results.csv")
                .exists()
            )


if __name__ == "__main__":
    unittest.main()
