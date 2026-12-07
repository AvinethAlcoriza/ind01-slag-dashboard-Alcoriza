from pathlib import Path
import matplotlib
matplotlib.use("Agg")  # Safe non-interactive backend for Flask servers
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import numpy as np
import pandas as pd
import plotly.express as px
import json


def load_and_filter_mines(filepath: str | Path) -> pd.DataFrame:
    """Load the waste dataset without applying unsupported filters."""
    df = pd.read_csv(filepath)
    df.columns = [col.strip() for col in df.columns]

    required = ["year", "waste_type", "value_tonnes"]
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    return df.reset_index(drop=True)


def clean_throughput_records(df: pd.DataFrame) -> pd.DataFrame:
    """Clean waste quantities and total material values without inventing data."""
    cleaned = df.copy()

    cleaned["Year"] = pd.to_numeric(
        cleaned["year"], errors="coerce"
    )

    cleaned["Residue_Tonnes"] = pd.to_numeric(
        cleaned["value_tonnes"], errors="coerce"
    )

    cleaned["Total_Material_Tonnes"] = pd.to_numeric(
        cleaned["total_material_tonnes"], errors="coerce"
    )

    # Keep records with a valid year and recorded waste quantity.
    cleaned = cleaned.dropna(
        subset=["Year", "Residue_Tonnes"]
    )

    cleaned["Year"] = cleaned["Year"].astype(int)

    # Remove invalid negative measurements.
    cleaned = cleaned[
        (cleaned["Residue_Tonnes"] >= 0) &
        (
            cleaned["Total_Material_Tonnes"].isna() |
            (cleaned["Total_Material_Tonnes"] > 0)
        )
    ]

    return cleaned.reset_index(drop=True)


def calculate_residue_ratios(
    df: pd.DataFrame
) -> tuple[pd.DataFrame, dict]:
    """Calculate recorded waste totals and ratios where valid."""
    metrics_df = df.copy()

    # Calculate a ratio only when total material is available.
    valid = (
        metrics_df["Total_Material_Tonnes"].notna() &
        (metrics_df["Total_Material_Tonnes"] > 0)
    )

    metrics_df["Residue_to_Total_Material_Ratio"] = np.nan

    metrics_df.loc[valid, "Residue_to_Total_Material_Ratio"] = (
        metrics_df.loc[valid, "Residue_Tonnes"] /
        metrics_df.loc[valid, "Total_Material_Tonnes"]
    ).round(4)

    summary = {
        "record_count": int(len(metrics_df)),
        "total_residue_tonnes": round(
            float(metrics_df["Residue_Tonnes"].sum()), 2
        ),
        "records_with_total_material": int(valid.sum()),
        "records_without_total_material": int((~valid).sum()),
        "average_residue_to_total_material_ratio": (
            round(
                float(
                    metrics_df.loc[
                        valid, "Residue_to_Total_Material_Ratio"
                    ].mean()
                ), 4
            ) if valid.any() else None
        ),
    }

    return metrics_df, summary



def generate_static_charts(
    df: pd.DataFrame,
    output_dir: str | Path
) -> list[str]:
    """Generate three static charts for mining waste analysis."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    saved_files = []

    if df is None or df.empty:
        return saved_files

    # Chart 1: Annual recorded mining waste
    yearly = (
        df.groupby("Year", as_index=False)["Residue_Tonnes"]
        .sum()
        .sort_values("Year")
    )

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(
        yearly["Year"],
        yearly["Residue_Tonnes"],
        marker="o",
        label="Recorded Mining Waste"
    )
    ax.set_title("Annual Mining Waste Generation")
    ax.set_xlabel("Year")
    ax.set_ylabel("Mining Waste (tonnes)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    c1 = out_path / "chart_1_annual_waste.png"
    fig.savefig(c1, dpi=150)
    plt.close(fig)
    saved_files.append(c1.name)

    # Chart 2: Distribution of recorded mining waste
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(
        df["Residue_Tonnes"].dropna(),
        bins=20,
        edgecolor="black",
        alpha=0.8
    )
    ax.set_title("Distribution of Mining Waste Quantities")
    ax.set_xlabel("Mining Waste (tonnes)")
    ax.set_ylabel("Number of Records")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    c2 = out_path / "chart_2_waste_distribution.png"
    fig.savefig(c2, dpi=150)
    plt.close(fig)
    saved_files.append(c2.name)

    # Chart 3: Total material compared with recorded waste
    paired = df[
        ["Total_Material_Tonnes", "Residue_Tonnes"]
    ].dropna()

    paired = paired[paired["Total_Material_Tonnes"] > 0]

    fig, ax = plt.subplots(figsize=(8, 4.5))

    if not paired.empty:
        ax.scatter(
            paired["Total_Material_Tonnes"],
            paired["Residue_Tonnes"],
            alpha=0.65
        )

    ax.set_title("Total Material vs. Recorded Mining Waste")
    ax.set_xlabel("Total Material (tonnes)")
    ax.set_ylabel("Mining Waste (tonnes)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    c3 = out_path / "chart_3_material_vs_waste.png"
    fig.savefig(c3, dpi=150)
    plt.close(fig)
    saved_files.append(c3.name)

    return saved_files



def generate_playable_animations(
    df: pd.DataFrame,
    output_dir: str | Path
) -> list[str]:
    """Generate two animations for mining waste analysis."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    saved_files = []

    if df is None or df.empty or "Year" not in df.columns:
        return saved_files

    # Group recorded waste by year and waste type.
    yearly_types = (
        df.groupby(
            ["Year", "waste_type"],
            as_index=False
        )["Residue_Tonnes"]
        .sum()
        .sort_values("Year")
    )

    # Animation 1: Playable Plotly animation by year.
    if not yearly_types.empty:
        max_value = yearly_types["Residue_Tonnes"].max()

        fig_anim = px.bar(
            yearly_types,
            x="waste_type",
            y="Residue_Tonnes",
            animation_frame="Year",
            range_y=[0, max(max_value * 1.15, 1)],
            title="Mining Waste by Type Across Years",
            labels={
                "waste_type": "Waste Type",
                "Residue_Tonnes": "Mining Waste (tonnes)"
            }
        )

        anim1_path = out_path / "anim_1_waste_by_year.html"
        fig_anim.write_html(
            str(anim1_path),
            include_plotlyjs="cdn"
        )
        saved_files.append(anim1_path.name)

    # Animation 2: Cumulative recorded waste GIF.
    yearly = (
        df.groupby("Year", as_index=False)["Residue_Tonnes"]
        .sum()
        .sort_values("Year")
    )

    if yearly.empty:
        return saved_files

    years = yearly["Year"].tolist()
    cumulative_waste = yearly["Residue_Tonnes"].cumsum().tolist()

    fig, ax = plt.subplots(figsize=(7.5, 4.2))

    def update(frame_idx):
        ax.clear()

        ax.plot(
            years[:frame_idx + 1],
            cumulative_waste[:frame_idx + 1],
            marker="o",
            linewidth=2
        )

        ax.set_xlim(
            min(years),
            max(years) if len(years) > 1 else min(years) + 1
        )

        ax.set_ylim(
            0,
            max(cumulative_waste) * 1.15
            if max(cumulative_waste) > 0 else 1
        )

        ax.set_title("Cumulative Recorded Mining Waste")
        ax.set_xlabel("Year")
        ax.set_ylabel("Cumulative Waste (tonnes)")
        ax.grid(True, alpha=0.3)

    animation = FuncAnimation(
        fig,
        update,
        frames=len(years),
        interval=400,
        repeat=True
    )

    anim2_path = out_path / "anim_2_cumulative_waste.gif"

    animation.save(
        str(anim2_path),
        writer=PillowWriter(fps=2)
    )

    plt.close(fig)
    saved_files.append(anim2_path.name)

    return saved_files


def compute_statistical_summary(df: pd.DataFrame) -> dict:
    """Calculate descriptive statistics, IQR outliers, correlation, and group stats."""
    summary = {
        "ddof_note": (
            "Sample variance and standard deviation use ddof=1 "
            "(n - 1 denominator)."
        ),
        "variables": {},
        "correlation": {},
        "outliers_iqr": {},
        "group_comparison": {},
    }

    if df is None or df.empty:
        return summary

    metrics = [
        col
        for col in [
            "Residue_Tonnes",
            "Total_Material_Tonnes",
            "Residue_to_Total_Material_Ratio",
        ]
        if col in df.columns
    ]

    for col in metrics:
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        n = int(len(series))
        if n == 0:
            continue

        q1 = float(np.percentile(series, 25))
        q3 = float(np.percentile(series, 75))
        iqr = float(q3 - q1)
        lower_fence = q1 - 1.5 * iqr
        upper_fence = q3 + 1.5 * iqr
        outlier_count = int(
            ((series < lower_fence) | (series > upper_fence)).sum()
        )

        mean_val = float(np.mean(series))
        median_val = float(np.median(series))
        std_val = float(np.std(series, ddof=1)) if n > 1 else 0.0
        var_val = float(np.var(series, ddof=1)) if n > 1 else 0.0
        skew_val = float(series.skew()) if n > 2 else 0.0
        data_range = float(np.max(series) - np.min(series))

        summary["variables"][col] = {
            "count": n,
            "mean": round(mean_val, 4),
            "median": round(median_val, 4),
            "std_dev_sample": round(std_val, 4),
            "variance_sample": round(var_val, 4),
            "skewness": round(skew_val, 4),
            "iqr": round(iqr, 4),
            "range": round(data_range, 4),
        }

        summary["outliers_iqr"][col] = {
            "q1": round(q1, 4),
            "q3": round(q3, 4),
            "iqr": round(iqr, 4),
            "lower_fence": round(lower_fence, 4),
            "upper_fence": round(upper_fence, 4),
            "flagged_count": outlier_count,
        }

    if "Total_Material_Tonnes" in df.columns and "Residue_Tonnes" in df.columns:
        paired = (
            df[["Total_Material_Tonnes", "Residue_Tonnes"]]
            .apply(pd.to_numeric, errors="coerce")
            .dropna()
        )
        paired = paired[paired["Total_Material_Tonnes"] > 0]
        if (
            len(paired) > 1
            and paired["Total_Material_Tonnes"].nunique() > 1
            and paired["Residue_Tonnes"].nunique() > 1
        ):
            pearson_r = float(
                np.corrcoef(
                    paired["Total_Material_Tonnes"], paired["Residue_Tonnes"]
                )[0, 1]
            )
            summary["correlation"]["total_material_vs_residue_pearson_r"] = round(
                pearson_r, 4
            )
        else:
            summary["correlation"]["total_material_vs_residue_pearson_r"] = None

    group_col = next(
        (c for c in ["type_mining", "waste_type"] if c in df.columns),
        None,
    )
    if group_col and "Residue_Tonnes" in df.columns:
        working_df = df.copy()
        cleaned_labels = (
            working_df[group_col]
            .fillna("Missing / Unspecified")
            .astype(str)
            .str.strip()
        )
        cleaned_labels = cleaned_labels.replace("", "Missing / Unspecified")
        working_df["_Group_Label"] = cleaned_labels

        grouped_stats = {}
        known_labels = [
            lbl
            for lbl in working_df["_Group_Label"].value_counts().index
            if lbl != "Missing / Unspecified"
        ]
        ordered_labels = known_labels + (
            ["Missing / Unspecified"]
            if "Missing / Unspecified" in working_df["_Group_Label"].values
            else []
        )

        for grp_name in ordered_labels:
            grp_df = working_df[working_df["_Group_Label"] == grp_name]
            vals = pd.to_numeric(
                grp_df["Residue_Tonnes"], errors="coerce"
            ).dropna()
            if len(vals) > 0:
                grouped_stats[str(grp_name)] = {
                    "count": int(len(vals)),
                    "mean_residue_tonnes": round(float(np.mean(vals)), 2),
                    "median_residue_tonnes": round(float(np.median(vals)), 2),
                    "std_residue_tonnes": (
                        round(float(np.std(vals, ddof=1)), 2)
                        if len(vals) > 1
                        else 0.0
                    ),
                }

        summary["group_comparison"] = {
            "group_column": group_col,
            "total_observations": int(len(working_df)),
            "grouped_observations_total": int(
                sum(g["count"] for g in grouped_stats.values())
            ),
            "groups": grouped_stats,
        }

    return summary


    import json


def export_analysis_outputs(
    df: pd.DataFrame,
    stats: dict,
    output_dir: str | Path = "outputs/tables",
) -> list[str]:
    """Export cleaned dataset and statistical summary tables for reproducibility."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    exported_files = []

    if df is not None and not df.empty:
        cleaned_csv = out_path / "cleaned_waste.csv"
        df.to_csv(cleaned_csv, index=False)
        exported_files.append(cleaned_csv.name)

    summary_json = out_path / "statistical_summary.json"
    with open(summary_json, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    exported_files.append(summary_json.name)

    groups = stats.get("group_comparison", {}).get("groups", {})
    if groups:
        group_df = pd.DataFrame.from_dict(groups, orient="index").reset_index()
        group_df = group_df.rename(columns={"index": stats["group_comparison"].get("group_column", "group")})
        group_csv = out_path / "group_comparison.csv"
        group_df.to_csv(group_csv, index=False)
        exported_files.append(group_csv.name)

    return exported_files