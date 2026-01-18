import numpy as np
import pandas as pd

class IdealFunctionFitter:
    """
    Finds best ideal function for each training function by minimizing SSE:
    SSE = sum((y_train - y_ideal)^2)
    """

    def __init__(self, train_df: pd.DataFrame, ideal_df: pd.DataFrame):
        self.train_df = train_df
        self.ideal_df = ideal_df

    def fit(self) -> dict:
        ideal_cols = [f"y{i}" for i in range(1, 51)]
        ideal_mat = self.ideal_df[ideal_cols].to_numpy()      # (n, 50)
        train_mat = self.train_df[["y1", "y2", "y3", "y4"]].to_numpy()  # (n, 4)

        best = {}
        for i in range(4):
            diffs = train_mat[:, i, None] - ideal_mat
            sse = np.sum(diffs ** 2, axis=0)
            best_idx = int(np.argmin(sse))      # 0..49
            best_ideal_no = best_idx + 1

            max_dev = float(np.max(np.abs(diffs[:, best_idx])))
            best[f"y{i+1}"] = {"ideal_no": best_ideal_no, "max_dev": max_dev, "sse": float(sse[best_idx])}

        return best
