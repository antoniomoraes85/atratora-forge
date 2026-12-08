from unittest import TestCase

import numpy as np
import pandas as pd

from segments import calendar, estimate
from predict import panel


class SegmentCalendarTests(TestCase):
    def test_calendar_and_empty_windows(self):
        day = pd.Timestamp('2025-04-18')
        events = pd.DataFrame({'date': [day, day], 'slot': [0, 1], 'serious': [True, False]})
        windows = calendar(panel(events, '2025-04-17', '2025-04-19'))
        self.assertEqual(len(windows), 12)
        self.assertEqual(windows.y.sum(), 1)
        self.assertEqual(windows.holiday.sum(), 4)
        self.assertTrue(windows.loc[windows.holiday, 'date'].eq(day).all())

    def test_forecast_uses_only_training_outcomes(self):
        days = pd.date_range('2024-01-01', '2024-12-31')
        events = pd.DataFrame({'date': days, 'slot': 0, 'serious': True})
        train = calendar(panel(events, days.min(), days.max()))
        target = calendar(panel(events, '2025-01-01', '2025-04-30'))
        for strength in [0, 4]:
            rates = estimate(train, target, strength)
            np.testing.assert_array_equal(rates, estimate(train, target.assign(y=999), strength))
            self.assertTrue(np.isfinite(rates).all())
            self.assertTrue((rates >= 0).all())
