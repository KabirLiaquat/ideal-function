import pandas as pd
from sqlalchemy.orm import Session
from .models import TrainingData, IdealFunctions, TestResult

class DataRepository:
    def __init__(self, session: Session):
        self.session = session

    def save_training(self, df: pd.DataFrame) -> None:
        self.session.query(TrainingData).delete()
        rows = [TrainingData(x=r.x, y1=r.y1, y2=r.y2, y3=r.y3, y4=r.y4) for r in df.itertuples(index=False)]
        self.session.bulk_save_objects(rows)
        self.session.commit()

    def save_ideal(self, df: pd.DataFrame) -> None:
        self.session.query(IdealFunctions).delete()
        rows = []
        for r in df.itertuples(index=False):
            row = {"x": r.x}
            for i in range(1, 51):
                row[f"y{i}"] = getattr(r, f"y{i}")
            rows.append(IdealFunctions(**row))
        self.session.bulk_save_objects(rows)
        self.session.commit()

    def save_test_results(self, df: pd.DataFrame) -> None:
        self.session.query(TestResult).delete()
        rows = []
        for r in df.itertuples(index=False):
            rows.append(TestResult(
                x=float(r.x),
                y=float(r.y),
                delta_y=None if pd.isna(r.delta_y) else float(r.delta_y),
                ideal_function_no=None if pd.isna(r.ideal_function_no) else int(r.ideal_function_no),
            ))
        self.session.bulk_save_objects(rows)
        self.session.commit()
