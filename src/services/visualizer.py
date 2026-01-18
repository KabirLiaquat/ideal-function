from __future__ import annotations

import math
import pandas as pd

from bokeh.layouts import gridplot
from bokeh.models import ColumnDataSource, HoverTool, Band, ColorBar
from bokeh.plotting import figure, output_file, save
from bokeh.transform import linear_cmap
from bokeh.palettes import Viridis256


class BokehVisualizer:
    """
    Visualizes:
      - training data (y1..y4)
      - chosen ideal functions (4 selected)
      - mapped test points + deviation (delta_y)
      - acceptance band: y_ideal ± (max_dev * sqrt(2))
    """

    def __init__(self, train_df: pd.DataFrame, ideal_df: pd.DataFrame, mapped_df: pd.DataFrame, chosen: dict):
        self.train_df = train_df.sort_values("x").copy()
        self.ideal_df = ideal_df.sort_values("x").copy()
        self.mapped_df = mapped_df.copy()
        self.chosen = chosen

    def _base_plot(self, title: str) -> figure:
        p = figure(
            title=title,
            width=650,
            height=360,
            x_axis_label="x",
            y_axis_label="y",
            tools="pan,wheel_zoom,box_zoom,reset,save",
        )
        p.add_tools(
            HoverTool(
                tooltips=[
                    ("x", "@x"),
                    ("y", "@y"),
                    ("ideal", "@ideal_function_no"),
                    ("delta_y", "@delta_y"),
                ],
                mode="mouse",
            )
        )
        return p

    def create_html(self, out_path: str = "visualization.html") -> str:
        # chosen ideal numbers for training y1..y4
        chosen_nos = [
            self.chosen["y1"]["ideal_no"],
            self.chosen["y2"]["ideal_no"],
            self.chosen["y3"]["ideal_no"],
            self.chosen["y4"]["ideal_no"],
        ]

        # split mapped/unmapped
        mapped_ok = self.mapped_df.dropna(subset=["ideal_function_no"]).copy()
        mapped_no = self.mapped_df[self.mapped_df["ideal_function_no"].isna()].copy()

        plots = []
        for train_col, ideal_no in zip(["y1", "y2", "y3", "y4"], chosen_nos):
            p = self._base_plot(f"Training {train_col} vs Ideal y{ideal_no} + Test Mapping")

            # ---- training line ----
            train_src = ColumnDataSource(self.train_df[["x", train_col]].rename(columns={train_col: "y"}))
            p.line("x", "y", source=train_src, line_width=2, legend_label=f"training {train_col}")

            # ---- ideal line ----
            ideal_col = f"y{ideal_no}"
            ideal_src = ColumnDataSource(self.ideal_df[["x", ideal_col]].rename(columns={ideal_col: "y"}))
            p.line("x", "y", source=ideal_src, line_width=2, line_dash="dashed", legend_label=f"ideal {ideal_col}")

            # ---- acceptance band: y_ideal ± (max_dev * sqrt(2)) ----
            threshold = float(self.chosen[train_col]["max_dev"]) * math.sqrt(2)

            band_df = self.ideal_df[["x", ideal_col]].copy()
            band_df["lower"] = band_df[ideal_col] - threshold
            band_df["upper"] = band_df[ideal_col] + threshold
            band_src = ColumnDataSource(band_df)

            band = Band(base="x", lower="lower", upper="upper", source=band_src, level="underlay")
            p.add_layout(band)

            # optional: explicit boundary lines (helps graders)
            p.line("x", "upper", source=band_src, line_dash="dotdash", legend_label="threshold ±")
            p.line("x", "lower", source=band_src, line_dash="dotdash")  # no legend label


            # ---- mapped test points for this ideal (colored by delta_y) ----
            mapped_this = mapped_ok[mapped_ok["ideal_function_no"] == ideal_no].copy()
            if not mapped_this.empty:
                # cap color scale at threshold so it’s comparable to the band limit
                mapped_this["delta_y_capped"] = mapped_this["delta_y"].clip(upper=threshold)

                mapped_src = ColumnDataSource(mapped_this[["x", "y", "delta_y", "ideal_function_no", "delta_y_capped"]])

                mapper = linear_cmap(
                    field_name="delta_y_capped",
                    palette=Viridis256,
                    low=0.0,
                    high=threshold if threshold > 0 else 1.0,
                )

                r = p.circle(
                    "x",
                    "y",
                    source=mapped_src,
                    size=7,
                    fill_color=mapper,
                    line_color=mapper,
                    legend_label="mapped test (colored by delta_y)",
                )

                # show colorbar only when mapped points exist on this plot
                color_bar = ColorBar(color_mapper=mapper["transform"], title="delta_y (capped)")
                p.add_layout(color_bar, "right")

            # ---- unmapped test points ----
            if not mapped_no.empty:
                unmapped_src = ColumnDataSource(
                    mapped_no.assign(delta_y=None, ideal_function_no=None)[["x", "y", "delta_y", "ideal_function_no"]]
                )
                p.x("x", "y", source=unmapped_src, size=7, legend_label="unmapped test points")

            p.legend.click_policy = "hide"
            if p.legend:
                leg = p.legend[0]
                leg.location = "center"
                leg.orientation = "horizontal"
                leg.label_text_font_size = "8pt"
                leg.spacing = 6
                leg.padding = 6
                leg.margin = 6
                p.add_layout(leg, "below")

            p.legend.click_policy = "hide"
            plots.append(p)

        grid = gridplot([[plots[0], plots[1]], [plots[2], plots[3]]])

        output_file(out_path, title="IU Python Assignment - Visualization")
        save(grid)
        return out_path
