import unittest
import pandas as pd
from research import features

class WeeklyFeaturesTest(unittest.TestCase):
    def test_future_and_current_counts_cannot_change_prior_features(self):
        data=pd.DataFrame(dict(uf='RS',week=pd.date_range('2025-01-06',periods=12,freq='7D'),
                               qty=120,speed=45,crashes=3,serious=1,observed=7))
        changed=data.copy()
        changed.loc[9:,['qty','speed','crashes','serious']]=10000
        cols=['lag_qty','lag_speed','crashes_prev','crashes_avg','serious_prev','serious_avg']
        pd.testing.assert_frame_equal(features(data).loc[:9,cols],features(changed).loc[:9,cols])
        data.loc[8,'observed']=0
        self.assertTrue(pd.isna(features(data).loc[9,'lag_qty']))
