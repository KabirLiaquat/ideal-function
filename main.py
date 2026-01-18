import pandas as pd
from src.db import make_engine, make_session, Base
from src.repositories import DataRepository
from src.services.fitter import IdealFunctionFitter
from src.services.mapper import TestDataMapper
from src.services.visualizer import BokehVisualizer

def main():
    # load csvs
    train = pd.read_csv("data/train.csv")
    ideal = pd.read_csv("data/ideal.csv")
    test  = pd.read_csv("data/test.csv")

    # db init
    engine = make_engine("assignment.db")
    Base.metadata.create_all(engine)
    session = make_session(engine)
    repo = DataRepository(session)

    repo.save_training(train)
    repo.save_ideal(ideal)

    # fit + map
    fitter = IdealFunctionFitter(train, ideal)
    chosen = fitter.fit()
    print("Chosen ideal functions:", chosen)

    mapper = TestDataMapper(test, ideal, chosen)
    mapped = mapper.map()
    repo.save_test_results(mapped)

    print("Saved test results:", mapped.shape)

    visualizer = BokehVisualizer(train, ideal, mapped, chosen)
    html_path = visualizer.create_html("visualization.html")
    print("Saved visualization:", html_path)

if __name__ == "__main__":
    main()
