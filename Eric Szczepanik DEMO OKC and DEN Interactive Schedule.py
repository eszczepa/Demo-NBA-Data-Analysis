import os
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Determine CSV path
csv_path = "Datasets/schedule_24_partial.csv"
if not os.path.exists(csv_path):
    csv_path = "Datasets/schedule_24_partial.csv"

# Load data
try:
    df = pd.read_csv(csv_path)
except FileNotFoundError:
    raise FileNotFoundError(f"Could not find {csv_path}.")

# Coerce season to int
if "season" in df.columns:
    df["season"] = pd.to_numeric(df["season"], errors="coerce").astype("Int64")

# Parse gamedate and drop rows with missing dates
if "gamedate" in df.columns:
    df["gamedate"] = pd.to_datetime(df["gamedate"], errors="coerce")
    df = df.dropna(subset=["gamedate"])

# Filter for season 2024 and teams OKC or DEN
teams = ["OKC", "DEN"]
df_2024 = df[(df["season"] == 2024) & df["team"].isin(teams)].copy()

# Sort and keep first 80 games per team
team_dfs = {}
for team in teams:
    tdf = df_2024[df_2024["team"] == team].sort_values("gamedate").head(80)
    # Add venue string for hover
    tdf["venue"] = tdf["home"].apply(lambda x: "Home" if bool(x) else "Away")
    team_dfs[team] = tdf

# Combine opponents to extend team_order if needed
team_order = [
    "POR", "GSW","SAC","LAC","LAL","PHX","UTA","MIN","MEM","NOP","DEN","SAS","HOU","DAL","OKC","---------WEST",
    "---------EAST", "MIL","CHI","IND","ATL","CLT","DET","CLE","TOR","ORL","MIA","WAS","PHI","BKN","NYK","BOS"
]
all_opponents = pd.concat([tdf["opponent"] for tdf in team_dfs.values()]).unique().tolist()
extra_opponents = [opp for opp in all_opponents if opp not in team_order]
team_order_full = team_order + extra_opponents

# Create single subplot to display both teams on one y-axis
fig = make_subplots(rows=1, cols=1)

marker_styles = {
    "OKC": dict(symbol="circle", size=10, color="#FFA500"),
    "DEN": dict(symbol="square", size=10, color="#003366"),
}

for team in teams:
    tdf = team_dfs[team]
    customdata = pd.DataFrame({
        "team": tdf["team"],
        "venue": tdf["venue"]
    }).to_numpy()
    # Add connecting line trace first so markers appear on top
    fig.add_trace(
        go.Scatter(
            x=tdf["gamedate"],
            y=tdf["opponent"],
            mode="lines",
            line=dict(color=marker_styles[team]["color"]),
            showlegend=False,
            hoverinfo="skip",
        ),
        row=1,
        col=1,
    )
    # Set neon green outlines for home games
    line_widths = [2 if bool(h) else 0 for h in tdf["home"]]
    marker_style = marker_styles[team].copy()
    marker_style.update(line=dict(color="#39FF14", width=line_widths))

    fig.add_trace(
        go.Scatter(
            x=tdf["gamedate"],
            y=tdf["opponent"],
            mode="markers",
            marker=marker_style,
            name=team,
            customdata=customdata,
            hovertemplate="Team: %{customdata[0]}<br>Opponent: %{y}<br>Date: %{x|%b %d, %Y}<br>%{customdata[1]}<extra></extra>",
        ),
        row=1,
        col=1,
    )

# Configure axes
min_date = min(tdf["gamedate"].min() for tdf in team_dfs.values())
max_date = max(tdf["gamedate"].max() for tdf in team_dfs.values())
fig.update_yaxes(
    title_text="Opponent",
    categoryorder="array",
    categoryarray=team_order_full,
    side="right",
    row=1,
    col=1,
)
fig.update_xaxes(
    type="date",
    tickformat="%b %Y",
    tickformatstops=[
        dict(dtickrange=[None, 86400000], value="%a %b %d, %Y"),
        dict(dtickrange=[86400000, 604800000], value="%a %b %d"),
        dict(dtickrange=[604800000, "M1"], value="%b %d"),
        dict(dtickrange=["M1", None], value="%b %Y"),
    ],
    range=[min_date, max_date],
    rangeslider_visible=True,
    row=1,
    col=1,
)

fig.update_layout(
    title="OKC & DEN — 2024 Season Schedule (First 80 Games)",
    height=900,
    showlegend=True,
)

# Save and show figure
fig.write_html("okc_den_schedule_2024_rangeslider.html", include_plotlyjs="cdn")
fig.show()

# Print counts
for team in teams:
    print(f"{team} games plotted: {len(team_dfs[team])}")