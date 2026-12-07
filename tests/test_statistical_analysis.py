import unittest

import numpy as np
import pandas as pd

from statistical_analysis import (
    confidence_interval,
    rank_biserial_effect,
    holm_correction,
    compare_paired
)


class TestStatisticalAnalysis(unittest.TestCase):

    def test_confidence_interval(self):

        low, high = confidence_interval(
            [10, 10, 10, 10]
        )

        self.assertEqual(low, 10)
        self.assertEqual(high, 10)

    def test_positive_effect(self):

        self.assertEqual(
            rank_biserial_effect([1, 2, 3]),
            1.0
        )

    def test_negative_effect(self):

        self.assertEqual(
            rank_biserial_effect([-1, -2, -3]),
            -1.0
        )

    def test_zero_effect(self):

        self.assertEqual(
            rank_biserial_effect([0, 0, 0]),
            0.0
        )

    def test_holm_correction(self):

        adjusted = holm_correction(
            [0.01, 0.04, 0.03]
        )

        np.testing.assert_allclose(
            adjusted,
            [0.03, 0.06, 0.06]
        )

    def test_identical_samples(self):

        df = pd.DataFrame({
            "seed": [0, 1, 2, 0, 1, 2],
            "algorithm": [
                "RR_Q4",
                "RR_Q4",
                "RR_Q4",
                "AdaptSched",
                "AdaptSched",
                "AdaptSched"
            ],
            "avg_waiting": [10, 20, 30, 10, 20, 30]
        })

        result = compare_paired(
            df,
            "RR_Q4",
            "avg_waiting"
        )

        self.assertEqual(result["p_value"], 1.0)
        self.assertEqual(result["effect_size"], 0.0)
        self.assertEqual(result["improvement_pct"], 0.0)


if __name__ == "__main__":
    unittest.main()
