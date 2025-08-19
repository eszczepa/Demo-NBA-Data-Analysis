import pandas as pd

# Load schedule data and restrict to seasons 2014-2023
schedule = pd.read_csv("Datasets/schedule.csv", parse_dates=["gamedate"])
schedule = schedule[(schedule["season"] >= 2014) & (schedule["season"] <= 2023)]

def count_four_in_six(dates):
    """Count non-overlapping 4-in-6 game stretches in a list of dates."""
    dates = sorted(dates)
    count = 0
    i = 0
    while i <= len(dates) - 4:
        if (dates[i + 3] - dates[i]).days <= 6:
            count += 1
            i += 4  # skip counted games to avoid overlap
        else:
            i += 1
    return count

# Count 4-in-6 stretches per team and season
four_in_six = (
    schedule.groupby(["season", "team"])["gamedate"]
            .apply(lambda s: count_four_in_six(list(s)))
            .reset_index(name="four_in_six_count")
)

# Games played per team-season
games = schedule.groupby(["season", "team"]).size().reset_index(name="games")

# Merge and adjust counts to a per-82 game basis
result = four_in_six.merge(games, on=["season", "team"])
result["four_in_six_per82"] = result["four_in_six_count"] / result["games"] * 82

# Average per team for each season
season_avg = (
    result.groupby("season")["four_in_six_per82"]
          .mean()
          .reset_index(name="avg_four_in_six_per_team")
)

# Overall mean across all ten seasons
overall_mean = season_avg["avg_four_in_six_per_team"].mean()

# Average per team across seasons (per-82)
team_avg = (
    result.groupby("team")["four_in_six_per82"]
          .mean()
          .reset_index(name="avg_four_in_six_per82")
)

# Identify teams with highest and lowest averages
max_avg = team_avg["avg_four_in_six_per82"].max()
min_avg = team_avg["avg_four_in_six_per82"].min()
top_teams = team_avg[team_avg["avg_four_in_six_per82"] == max_avg]
bottom_teams = team_avg[team_avg["avg_four_in_six_per82"] == min_avg]

# Display detailed results
print(result.sort_values(["season", "team"]).to_string(index=False))
print("\nAverage 4-in-6 stretches per team (per 82 games):")
print(season_avg.to_string(index=False))
print(f"\nMean of season averages across 2014-2023: {overall_mean:.3f}")

print("\nTeam averages (per 82 games) across 2014-2023:")
print(team_avg.sort_values("team").to_string(index=False))
print("\nHighest average 4-in-6 stretches:")
print(top_teams.to_string(index=False))
print("\nLowest average 4-in-6 stretches:")
print(bottom_teams.to_string(index=False))

