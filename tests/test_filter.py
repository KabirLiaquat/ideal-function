import pandas as pd
from src.services.fitter import IdealFunctionFitter

def test_fitter_selects_lowest_sse_ideal_function():
    # training: y1 matches ideal y2 perfectly, others are irrelevant here
    train = pd.DataFrame({
        "x": [0, 1, 2],
        "y1": [1, 2, 3],
        "y2": [0, 0, 0],
        "y3": [0, 0, 0],
        "y4": [0, 0, 0],
    })

    # ideal: y1 is wrong, y2 matches y1 exactly, y3..y50 exist but set to 0
    ideal = {"x": [0, 1, 2]}
    ideal["y1"] = [9, 9, 9]
    ideal["y2"] = [1, 2, 3]  # perfect match for train y1
    for i in range(3, 51):
        ideal[f"y{i}"] = [0, 0, 0]
    ideal = pd.DataFrame(ideal)

    fitter = IdealFunctionFitter(train, ideal)
    chosen = fitter.fit()

    assert chosen["y1"]["ideal_no"] == 2
    assert chosen["y1"]["sse"] == 0.0
    assert chosen["y1"]["max_dev"] == 0.0


def test_fitter_computes_max_deviation_correctly():
    train = pd.DataFrame({
        "x": [0, 1, 2],
        "y1": [1, 2, 4],  # last point deviates by 1 from ideal y1 below
        "y2": [0, 0, 0],
        "y3": [0, 0, 0],
        "y4": [0, 0, 0],
    })

    ideal = {"x": [0, 1, 2]}
    ideal["y1"] = [1, 2, 3]  # deviation at x=2 is |4-3| = 1
    for i in range(2, 51):
        ideal[f"y{i}"] = [0, 0, 0]
    ideal = pd.DataFrame(ideal)

    fitter = IdealFunctionFitter(train, ideal)
    chosen = fitter.fit()

    assert chosen["y1"]["ideal_no"] == 1
    assert chosen["y1"]["max_dev"] == 1.0
