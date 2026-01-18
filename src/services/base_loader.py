from abc import ABC, abstractmethod
import pandas as pd

class BaseCSVLoader(ABC):
    """Abstract loader for CSV datasets (inheritance requirement)."""

    def __init__(self, path: str):
        self.path = path

    def read(self) -> pd.DataFrame:
        df = pd.read_csv(self.path)
        return self.validate(df)

    @abstractmethod
    def validate(self, df: pd.DataFrame) -> pd.DataFrame:
        ...
