# Indian Kids Screen Time: Data Cleaning and Visualization

This project cleans and analyzes a raw dataset about screen-time habits among Indian children. It demonstrates a complete beginner-friendly data workflow: loading data, handling missing values, removing duplicates, treating outliers, creating derived features, and visualizing key insights.

## Project Objectives

- Clean a raw CSV dataset using Python and Pandas.
- Handle missing values, duplicate records, and numeric outliers.
- Create visual reports using Matplotlib and Seaborn.
- Summarize insights in a format suitable for GitHub and portfolio use.

## Dataset

Raw file:

- `data/raw/Indian_Kids_Screen_Time.csv`

Main columns:

- `Age`
- `Gender`
- `Avg_Daily_Screen_Time_hr`
- `Primary_Device`
- `Exceeded_Recommended_Limit`
- `Educational_to_Recreational_Ratio`
- `Health_Impacts`
- `Urban_or_Rural`

## Project Structure

```text
.
├── data/
│   ├── raw/
│   │   └── Indian_Kids_Screen_Time.csv
│   └── processed/
│       └── cleaned_indian_kids_screen_time.csv
├── reports/
│   ├── figures/
│   │   ├── common_health_impacts.png
│   │   ├── limit_status_by_area.png
│   │   ├── screen_time_by_device.png
│   │   └── screen_time_distribution.png
│   └── summary.md
├── src/
│   └── screen_time_analysis.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Cleaning Steps

The script performs the following preprocessing steps:

- Standardizes column names.
- Removes duplicate rows.
- Converts numeric columns to valid numeric types.
- Fills missing numeric values with the median.
- Fills missing categorical values with the mode.
- Converts the recommended-limit column into a boolean value.
- Caps numeric outliers using the IQR method.
- Adds a `screen_time_category` feature.

## Visualizations

The analysis generates these charts:

- Distribution of average daily screen time.
- Average screen time by primary device.
- Recommended limit status by urban/rural area.
- Most common reported health impacts.

## How to Run

1. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the analysis:

```bash
python src/screen_time_analysis.py
```

## Outputs

After running the script, generated files will appear in:

- `data/processed/cleaned_indian_kids_screen_time.csv`
- `reports/summary.md`
- `reports/figures/`

## Key Skills Demonstrated

- Data preprocessing with Pandas
- Missing-value treatment
- Duplicate detection and removal
- Outlier handling using IQR
- Feature engineering
- Data visualization with Matplotlib and Seaborn
- Data storytelling through a summary report

