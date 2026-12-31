"""
filters.py — Filter & Data Processing Functions
La Liga EDA Dashboard

Data loading and cleaning is done with Pandas:
  1. Column names are stripped of stray whitespace.
  2. Duplicate rows are dropped.
  3. Match dates are parsed to real datetimes (day-first, e.g. 11/08/2023);
     rows whose date or team names cannot be parsed are dropped.
  4. Team names and result codes are stripped / normalised.
  5. Core match-stat columns are coerced to numbers; invalid entries become
     NaN and are filled with the column median so charts never crash.
     (Bookmaker-odds columns keep their missing values — they are not used
     by the dashboard, and inventing odds would distort the data.)
  6. Derived columns are added: TotalGoals, TotalShots, TotalYellow,
     TotalRed, Month / MonthNum and readable Result labels.
"""

import pandas as pd

# Core match statistics used by the dashboard charts and filters.
CORE_NUMERIC_COLS = [
    "FTHG", "FTAG", "HTHG", "HTAG",          # goals (full-time / half-time)
    "HS", "AS", "HST", "AST",                # shots / shots on target
    "HF", "AF", "HC", "AC",                  # fouls / corners
    "HY", "AY", "HR", "AR",                  # yellow / red cards
]

RESULT_LABELS = {"H": "Home Win", "A": "Away Win", "D": "Draw"}


def load_data(filepath: str = "data/SP1.csv") -> pd.DataFrame:
    """Load and clean the La Liga dataset from ``filepath``."""
    df = pd.read_csv(filepath)

    # 1. Clean column names
    df.columns = [str(c).strip() for c in df.columns]

    # 2. Drop exact duplicate rows
    df = df.drop_duplicates()

    # 3. Parse dates (day-first format in the source file)
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")

    # 4. Normalise text columns: strip whitespace, collapse double spaces
    for col in ("HomeTeam", "AwayTeam"):
        df[col] = (
            df[col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
        )
    for col in ("FTR", "HTR"):
        df[col] = df[col].astype(str).str.strip().str.upper()

    # Rows without a usable date or team names cannot be plotted/filtered
    df = df.dropna(subset=["Date"])
    df = df[(df["HomeTeam"] != "") & (df["AwayTeam"] != "")
            & (df["HomeTeam"] != "nan") & (df["AwayTeam"] != "nan")]

    # 5. Coerce core stats to numeric; fill missing/invalid with the median
    for col in CORE_NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df[col] = df[col].fillna(df[col].median())

    # 6. Derived columns
    df["TotalGoals"] = df["FTHG"] + df["FTAG"]
    df["TotalShots"] = df["HS"] + df["AS"]
    df["TotalYellow"] = df["HY"] + df["AY"]
    df["TotalRed"] = df["HR"] + df["AR"]
    df["Month"] = df["Date"].dt.month_name()
    df["MonthNum"] = df["Date"].dt.month

    # Readable result labels (unknown codes stay visible instead of NaN)
    df["Result"] = df["FTR"].map(RESULT_LABELS).fillna("Unknown")
    df["HTResult"] = df["HTR"].map(RESULT_LABELS).fillna("Unknown")

    return df.sort_values("Date").reset_index(drop=True)


def apply_filters(
    df: pd.DataFrame,
    search_text: str = "",
    selected_teams: list = None,
    selected_results: list = None,
    date_from=None,
    date_to=None,
    goals_range: tuple = (0, 20),
    shots_range: tuple = (0, 100),
) -> pd.DataFrame:
    """Apply all dashboard filters and return the filtered dataframe.

    Every chart and KPI card in app.py is drawn from the dataframe returned
    here, so all visualisations update together when any filter changes.
    """
    filtered = df.copy()

    # Search / text filter — keyword in either team name
    if search_text:
        mask = (
            filtered["HomeTeam"].str.contains(search_text, case=False, na=False)
            | filtered["AwayTeam"].str.contains(search_text, case=False, na=False)
        )
        filtered = filtered[mask]

    # Category / multi-select filter — matches involving any selected team
    if selected_teams:
        mask = (
            filtered["HomeTeam"].isin(selected_teams)
            | filtered["AwayTeam"].isin(selected_teams)
        )
        filtered = filtered[mask]

    # Multi-select filter — match result
    if selected_results:
        filtered = filtered[filtered["Result"].isin(selected_results)]

    # Date range filter
    if date_from:
        filtered = filtered[filtered["Date"] >= pd.Timestamp(date_from)]
    if date_to:
        filtered = filtered[filtered["Date"] <= pd.Timestamp(date_to)]

    # Numerical range slider — total goals
    filtered = filtered[
        (filtered["TotalGoals"] >= goals_range[0])
        & (filtered["TotalGoals"] <= goals_range[1])
    ]

    # Numerical range slider — total shots
    filtered = filtered[
        (filtered["TotalShots"] >= shots_range[0])
        & (filtered["TotalShots"] <= shots_range[1])
    ]

    return filtered


def get_kpi_stats(df: pd.DataFrame) -> dict:
    """Compute KPI summary values (safe on an empty dataframe)."""
    if len(df) == 0:
        return {k: 0 for k in ["total_matches", "total_goals", "avg_goals",
                                "home_wins", "away_wins", "draws",
                                "avg_shots", "most_goals_match"]}
    return {
        "total_matches": len(df),
        "total_goals": int(df["TotalGoals"].sum()),
        "avg_goals": round(df["TotalGoals"].mean(), 2),
        "home_wins": int((df["FTR"] == "H").sum()),
        "away_wins": int((df["FTR"] == "A").sum()),
        "draws": int((df["FTR"] == "D").sum()),
        "avg_shots": round(df["TotalShots"].mean(), 1),
        "most_goals_match": int(df["TotalGoals"].max()),
    }
