import math
import pandas as pd
from src.services.mapper import TestDataMapper

def _make_ideal_df():
    # ideal functions with x index: y1 is linear, y2 is far away
    ideal = {"x": [0, 1, 2]}
    ideal["y1"] = [1, 2, 3]
    ideal["y2"] = [10, 10, 10]
    for i in range(3, 51):
        ideal[f"y{i}"] = [0, 0, 0]
    return pd.DataFrame(ideal)

def test_mapper_maps_point_when_within_threshold():
    ideal = _make_ideal_df()
    test = pd.DataFrame({"x": [2], "y": [3.4]})  # delta=0.4 from ideal y1 at x=2

    chosen = {
        "y1": {"ideal_no": 1, "max_dev": 0.3, "sse": 0.0},
        "y2": {"ideal_no": 2, "max_dev": 0.0, "sse": 0.0},
        "y3": {"ideal_no": 3, "max_dev": 0.0, "sse": 0.0},
        "y4": {"ideal_no": 4, "max_dev": 0.0, "sse": 0.0},
    }

    # threshold for y1: 0.3 * sqrt(2) ≈ 0.424..., so 0.4 should map
    mapper = TestDataMapper(test, ideal, chosen)
    mapped = mapper.map()

    assert mapped.loc[0, "ideal_function_no"] == 1
    assert abs(mapped.loc[0, "delta_y"] - 0.4) < 1e-9

def test_mapper_does_not_map_point_outside_threshold():
    ideal = _make_ideal_df()
    test = pd.DataFrame({"x": [2], "y": [3.6]})  # delta=0.6 from ideal y1 at x=2

    chosen = {
        "y1": {"ideal_no": 1, "max_dev": 0.3, "sse": 0.0},
        "y2": {"ideal_no": 2, "max_dev": 0.0, "sse": 0.0},
        "y3": {"ideal_no": 3, "max_dev": 0.0, "sse": 0.0},
        "y4": {"ideal_no": 4, "max_dev": 0.0, "sse": 0.0},
    }

    # threshold for y1: ~0.424, so 0.6 should NOT map
    mapper = TestDataMapper(test, ideal, chosen)
    mapped = mapper.map()

    assert math.isnan(mapped.loc[0, "ideal_function_no"])
    assert math.isnan(mapped.loc[0, "delta_y"])

def test_mapper_chooses_smallest_delta_when_multiple_valid():
    # Create ideal with two chosen ideals that are both within threshold
    ideal = _make_ideal_df()
    # At x=2: y1=3, y2=10; we'll craft a test point closer to y1
    test = pd.DataFrame({"x": [2], "y": [3.2]})  # delta to y1=0.2

    chosen = {
        "y1": {"ideal_no": 1, "max_dev": 1.0, "sse": 0.0},  # threshold ~1.414
        "y2": {"ideal_no": 2, "max_dev": 100.0, "sse": 0.0},# threshold huge, also valid but delta bigger
        "y3": {"ideal_no": 3, "max_dev": 0.0, "sse": 0.0},
        "y4": {"ideal_no": 4, "max_dev": 0.0, "sse": 0.0},
    }

    mapper = TestDataMapper(test, ideal, chosen)
    mapped = mapper.map()

    assert mapped.loc[0, "ideal_function_no"] == 1
    assert abs(mapped.loc[0, "delta_y"] - 0.2) < 1e-9
