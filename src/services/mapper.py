import math
import pandas as pd
import numpy as np

class TestDataMapper:
    """
    Maps each test point to one of the chosen ideal functions if:
    delta <= max_train_deviation * sqrt(2)
    """

    def __init__(self, test_df: pd.DataFrame, ideal_df: pd.DataFrame, chosen: dict):
        self.test_df = test_df
        self.ideal_df = ideal_df.set_index("x")
        self.chosen = chosen  # output of fitter.fit()

    def map(self) -> pd.DataFrame:
        chosen_ideal_nos = [self.chosen["y1"]["ideal_no"], self.chosen["y2"]["ideal_no"],
                            self.chosen["y3"]["ideal_no"], self.chosen["y4"]["ideal_no"]]

        thresholds = np.array([
            self.chosen["y1"]["max_dev"],
            self.chosen["y2"]["max_dev"],
            self.chosen["y3"]["max_dev"],
            self.chosen["y4"]["max_dev"],
        ]) * math.sqrt(2)

        ideal_cols = [f"y{n}" for n in chosen_ideal_nos]
        ideal_lookup = self.ideal_df[ideal_cols]

        out = []
        for r in self.test_df.itertuples(index=False):
            ideals = ideal_lookup.loc[r.x].to_numpy()
            deltas = np.abs(r.y - ideals)

            ok = deltas <= thresholds
            if not ok.any():
                out.append((r.x, r.y, float("nan"), float("nan")))
            else:
                idx = int(np.argmin(np.where(ok, deltas, np.inf)))
                out.append((r.x, r.y, float(deltas[idx]), int(chosen_ideal_nos[idx])))

        return pd.DataFrame(out, columns=["x", "y", "delta_y", "ideal_function_no"])
