import pandas as pd
from .base_loader import BaseCSVLoader
from ..exceptions import DataValidationError

class XYLoader(BaseCSVLoader):
    """Loader for files that contain X and Y columns."""

    def validate(self, df: pd.DataFrame) -> pd.DataFrame:
        cols = [c.strip() for c in df.columns]
        df.columns = cols
        if "x" not in df.columns or "y" not in df.columns:
            raise DataValidationError(f"{self.path} must contain columns: X, Y")
        return df.rename(columns={"X":"x", "Y":"y", "x":"x", "y":"y"})

class IdealLoader(BaseCSVLoader):
    """Loader for ideal functions: X + Y1..Y50 columns."""

    def validate(self, df: pd.DataFrame) -> pd.DataFrame:
        df.columns = [c.strip().lower() for c in df.columns]
        if "x" not in df.columns:
            raise DataValidationError("Ideal functions CSV must contain column X")
        for i in range(1, 51):
            if f"y{i}" not in df.columns:
                raise DataValidationError(f"Ideal functions missing column y{i}")
        return df
