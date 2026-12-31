# La Liga EDA Dashboard — Season 2023/24

An interactive Exploratory Data Analysis dashboard for one full season of
Spanish La Liga football: match results, goals, shots, fouls, corners and
cards for all 20 teams, explored with Pandas, Matplotlib, Seaborn and
Streamlit.

- **Course:** Exploratory Data Analysis
- **Instructor:** Ali Hassan Sherazi
- **Submission date:** 31 December 2026
- **Deployed dashboard:** _link to be added after Streamlit deployment_

## Dataset

| Item | Detail |
|---|---|
| File | `data/SP1.csv` (original file name kept, as downloaded) |
| League / season | La Liga (Spain, first division), 2023/24 |
| Matches | 380 (20 teams, 11 August 2023 – 26 May 2024) |
| Columns | 105 (match info, goals, shots, fouls, corners, cards, bookmaker odds) |

**Source and licence note:** the file name `SP1.csv` (`SP1` is the code for
the Spanish first division) and the column format (`Div`, `Date`,
`HomeTeam`, `AwayTeam`, `FTHG`, `FTAG`, `FTR`, `HS`, `AS`, `HC`, `AC`,
`HY`, `AY`, `B365H`, ...) match the free CSV downloads published by
[Football-Data.co.uk](https://www.football-data.co.uk/)
(`https://www.football-data.co.uk/mmz4281/2324/SP1.csv` for the 2023/24
season; column key at <https://www.football-data.co.uk/notes.txt>).
The original project README did not state the source explicitly, so this
attribution is based on the file name and format. Football-Data.co.uk
provides the data free of charge for personal/educational use; please
credit Football-Data.co.uk as the original source if you reuse it, and
check their site for current terms before any commercial use.

> **Dataset note:** 380 rows is one complete league season. This is below
> the 1,000-row guideline in the project description. No rows have been
> duplicated or fabricated to inflate the size; the dashboard instead
> explores the season in depth (105 columns, every match, all 20 teams).
> Adding further seasons (e.g. `SP1.csv` for 2022/23, 2024/25) would be
> the honest way to pass 1,000 rows.

### Key columns

| Column | Meaning |
|---|---|
| `Div` | League division code (`SP1` = La Liga) |
| `Date`, `Time` | Match date (day-first) and kick-off time |
| `HomeTeam`, `AwayTeam` | Teams |
| `FTHG`, `FTAG`, `FTR` | Full-time home goals, away goals, result (`H`/`D`/`A`) |
| `HTHG`, `HTAG`, `HTR` | Half-time goals and result |
| `HS`, `AS` / `HST`, `AST` | Shots / shots on target (home, away) |
| `HF`, `AF` / `HC`, `AC` | Fouls / corners (home, away) |
| `HY`, `AY` / `HR`, `AR` | Yellow / red cards (home, away) |
| `B365H` ... `AvgCAHA` | Bookmaker odds (pre-match and closing); not used by the charts |

Derived columns added during cleaning: `TotalGoals`, `TotalShots`,
`TotalYellow`, `TotalRed`, `Month`, `MonthNum`, `Result`, `HTResult`.

### Data cleaning (Pandas, in `filters.py`)

1. Column names stripped of stray whitespace; duplicate rows dropped
   (none were present).
2. `Date` parsed to datetime (day-first); rows with unusable dates or
   team names dropped (none needed dropping).
3. Team names stripped/normalised; result codes normalised to `H`/`D`/`A`.
4. Core stat columns coerced to numeric; missing/invalid values filled
   with the column median (the core stats were in fact complete).
5. Missing values exist only in some bookmaker-odds columns (1,205 cells,
   mostly `IWH/IWD/IWA` and closing-odds columns). They are left as
   missing rather than invented, because the dashboard does not use odds.

## Project structure

```
dashboard_project/
|-- data/
|   `-- SP1.csv            <- dataset, original file name
|-- notebooks/
|   `-- analysis.ipynb     <- Exploratory Data Analysis notebook
|-- app.py                 <- main Streamlit dashboard application
|-- charts.py              <- chart / visualization functions (10 chart types)
|-- filters.py             <- data loading, cleaning and filter functions
|-- requirements.txt       <- required Python packages
`-- README.md              <- this documentation
```

## Install and run locally

Requires Python 3.9+.

```bash
# 1. (Optional but recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the dashboard
streamlit run app.py
# equivalent: python -m streamlit run app.py
```

Then open the local URL Streamlit prints (usually
<http://localhost:8501>). The app loads `data/SP1.csv` relative to
`app.py`, so it works from any working directory and on Streamlit
Community Cloud (main file path: `app.py`).

To run the EDA notebook instead:

```bash
jupyter notebook notebooks/analysis.ipynb
```

## Dashboard features

**KPI cards** (update with the filters): total matches, total goals,
average goals per match, average shots per match, home wins, away wins,
draws, most goals in a match.

**Filters** (sidebar; every filter updates all KPIs, charts and the data
table at the same time):

- Search / text filter — keyword in either team name
- Category filter — single-team dropdown
- Multi-select filters — teams and match results (Home Win / Away Win / Draw)
- Date range filter — from/to dates within the season
- Numerical range sliders — total goals per match, total shots per match
- Reset All Filters button — restores every filter to its default

**Charts** (all ten required types, consistent blue-based theme, titles,
axis labels and legends where useful; each chart can be downloaded as PNG):

1. Pie chart — match result distribution
2. Histogram — total goals per match (mean/median lines)
3. Line chart — average goals trend by month (season order, Aug–May)
4. Bar chart — total goals scored by each team
5. Scatter plot — home shots vs away shots, coloured by result
6. Box plot — spread of goals and shots statistics
7. Heatmap — correlation matrix of goals, shots and cards
8. Area chart — cumulative goals over the season
9. Count plot — total wins per team (home + away)
10. Violin plot — goals distribution by match result

A filtered data table with a CSV download button is shown at the bottom.
If the filters match no matches, the dashboard shows a clear message
instead of crashing.

## Main insights

1. **Home advantage is real:** home teams won 43.9% of matches, against
   27.9% away wins and 28.2% draws.
2. **Goals:** 1,005 goals in 380 matches (2.64 per match). Most matches
   produced 2–3 goals; the highest-scoring match had 8 goals.
3. **Attack gap:** Real Madrid (87 goals), Girona (85) and Barcelona (79)
   scored far more than Cadiz (26) and Vallecano (29) — the leaders found
   the net more than three times as often as the bottom team.
4. **Wins follow goals:** Real Madrid also won the most matches (29),
   followed by Barcelona (26) and Girona (25).
5. **Shots are not everything:** total shots correlate with total goals
   at only about 0.34 (home shots vs home goals about 0.19), so creating
   better chances matters more than shooting more often.
6. **Discipline:** yellow and red cards show almost no correlation with
   scoring — aggression does not buy goals.
7. **Season rhythm:** goals accumulate steadily across the season, with
   monthly averages moving in a fairly narrow band rather than collapsing
   in mid-season.

## Tech stack

Python · Pandas (loading, cleaning, filtering, aggregation) · NumPy ·
Matplotlib and Seaborn (charts) · Streamlit (interactive frontend).
