from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = ROOT_DIR / "data" / "raw" / "Indian_Kids_Screen_Time.csv"
PROCESSED_DATA_PATH = ROOT_DIR / "data" / "processed" / "cleaned_indian_kids_screen_time.csv"
FIGURES_DIR = ROOT_DIR / "reports" / "figures"
SUMMARY_PATH = ROOT_DIR / "reports" / "summary.md"


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )
    return df


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = standardize_columns(df)

    initial_rows = len(df)
    duplicate_rows = int(df.duplicated().sum())
    missing_before = df.isna().sum().to_dict()

    df = df.drop_duplicates().copy()

    numeric_columns = [
        "age",
        "avg_daily_screen_time_hr",
        "educational_to_recreational_ratio",
    ]
    categorical_columns = [
        "gender",
        "primary_device",
        "exceeded_recommended_limit",
        "health_impacts",
        "urban_or_rural",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")
        df[column] = df[column].fillna(df[column].median())

    for column in categorical_columns:
        df[column] = df[column].astype("string").str.strip()
        mode = df[column].mode(dropna=True)
        fill_value = mode.iloc[0] if not mode.empty else "Unknown"
        df[column] = df[column].fillna(fill_value)

    df["exceeded_recommended_limit"] = (
        df["exceeded_recommended_limit"]
        .astype("string")
        .str.lower()
        .map({"true": True, "false": False})
        .fillna(False)
    )

    outlier_counts = {}
    for column in numeric_columns:
        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        outliers = (df[column] < lower_bound) | (df[column] > upper_bound)
        outlier_counts[column] = int(outliers.sum())
        df[column] = df[column].clip(lower_bound, upper_bound)

    df["screen_time_category"] = pd.cut(
        df["avg_daily_screen_time_hr"],
        bins=[0, 2, 4, 6, float("inf")],
        labels=["Low", "Moderate", "High", "Very High"],
        include_lowest=True,
    )

    cleaning_report = {
        "initial_rows": initial_rows,
        "final_rows": len(df),
        "duplicate_rows_removed": duplicate_rows,
        "missing_values_before": missing_before,
        "missing_values_after": df.isna().sum().to_dict(),
        "outliers_capped": outlier_counts,
    }
    return df, cleaning_report


def save_visualizations(df: pd.DataFrame) -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="Set2")

    plt.figure(figsize=(8, 5))
    sns.histplot(df["avg_daily_screen_time_hr"], bins=20, kde=True)
    plt.title("Distribution of Average Daily Screen Time")
    plt.xlabel("Average Daily Screen Time (hours)")
    plt.ylabel("Number of Children")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "screen_time_distribution.png", dpi=150)
    plt.close()

    plt.figure(figsize=(8, 5))
    sns.barplot(
        data=df,
        x="primary_device",
        y="avg_daily_screen_time_hr",
        errorbar=None,
    )
    plt.title("Average Screen Time by Primary Device")
    plt.xlabel("Primary Device")
    plt.ylabel("Average Daily Screen Time (hours)")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "screen_time_by_device.png", dpi=150)
    plt.close()

    plt.figure(figsize=(8, 5))
    sns.countplot(data=df, x="urban_or_rural", hue="exceeded_recommended_limit")
    plt.title("Recommended Limit Status by Area")
    plt.xlabel("Area")
    plt.ylabel("Number of Children")
    plt.legend(title="Exceeded Limit")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "limit_status_by_area.png", dpi=150)
    plt.close()

    top_health_impacts = (
        df["health_impacts"]
        .str.split(", ")
        .explode()
        .str.strip()
        .value_counts()
        .head(8)
        .reset_index()
    )
    top_health_impacts.columns = ["health_impact", "count"]

    plt.figure(figsize=(9, 5))
    sns.barplot(data=top_health_impacts, y="health_impact", x="count")
    plt.title("Most Common Reported Health Impacts")
    plt.xlabel("Count")
    plt.ylabel("Health Impact")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "common_health_impacts.png", dpi=150)
    plt.close()


def write_summary(df: pd.DataFrame, report: dict) -> None:
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)

    exceeded_rate = df["exceeded_recommended_limit"].mean() * 100
    avg_screen_time = df["avg_daily_screen_time_hr"].mean()
    top_device = df["primary_device"].mode().iloc[0]
    top_health_impact = (
        df["health_impacts"]
        .str.split(", ")
        .explode()
        .str.strip()
        .value_counts()
        .idxmax()
    )

    summary = f"""# Screen Time Analysis Summary

## Cleaning Results
- Initial rows: {report["initial_rows"]}
- Final rows: {report["final_rows"]}
- Duplicate rows removed: {report["duplicate_rows_removed"]}
- Outliers capped using IQR method: {report["outliers_capped"]}

## Key Findings
- Average daily screen time is {avg_screen_time:.2f} hours.
- {exceeded_rate:.1f}% of children exceeded the recommended screen time limit.
- The most common primary device is {top_device}.
- The most common reported health impact is {top_health_impact}.

## Visual Outputs
- `reports/figures/screen_time_distribution.png`
- `reports/figures/screen_time_by_device.png`
- `reports/figures/limit_status_by_area.png`
- `reports/figures/common_health_impacts.png`
"""
    SUMMARY_PATH.write_text(summary, encoding="utf-8")


def main() -> None:
    df = pd.read_csv(RAW_DATA_PATH)
    cleaned_df, cleaning_report = clean_dataset(df)

    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(PROCESSED_DATA_PATH, index=False)

    save_visualizations(cleaned_df)
    write_summary(cleaned_df, cleaning_report)
    print(f"Cleaned dataset saved to: {PROCESSED_DATA_PATH}")
    print(f"Figures saved to: {FIGURES_DIR}")
    print(f"Summary saved to: {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
