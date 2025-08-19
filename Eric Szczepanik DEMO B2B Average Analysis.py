import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load and clean data

def main():
    # Read schedule
    df = pd.read_csv("Datasets/schedule.csv")
    # Drop duplicates
    df = df.drop_duplicates()
    # Coerce season to int
    df['season'] = pd.to_numeric(df['season'], errors='coerce')
    # Parse gamedate
    df['gamedate'] = pd.to_datetime(df['gamedate'], errors='coerce')
    # Drop rows with missing season or gamedate
    df = df.dropna(subset=['season', 'gamedate'])
    df['season'] = df['season'].astype(int)

    # Compute B2B sets per team and season
    b2b_records = []
    for (team, season), group in df.groupby(['team', 'season']):
        group = group.sort_values('gamedate')
        if len(group) < 2:
            b2b_sets = 0
        else:
            diff_days = group['gamedate'].diff().dt.days
            b2b_sets = int((diff_days == 1).sum())
        b2b_records.append({'season': season, 'team': team, 'b2b_sets': b2b_sets})

    b2b_df = pd.DataFrame(b2b_records)

    # League average B2Bs per team
    league_avg = b2b_df.groupby('season')['b2b_sets'].mean().reset_index(name='league_avg_b2b')

    # OKC Back-2-Backss
    okc = b2b_df[b2b_df['team'] == 'OKC'][['season', 'b2b_sets']].rename(columns={'b2b_sets': 'okc_b2b'})

    summary = league_avg.merge(okc, on='season', how='left').sort_values('season')

    # Plotting
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(summary['season'], summary['league_avg_b2b'], label='League Avg')
    okc_plot = summary.dropna(subset=['okc_b2b'])
    if not okc_plot.empty:
        ax.plot(okc_plot['season'], okc_plot['okc_b2b'], linestyle='--', label='OKC')

    ax.set_xlabel('Season (start year)', fontweight='bold')
    ax.set_ylabel('B2B sets per team', fontweight='bold')
    ax.set_title('Back-to-Backs Over Time: OKC vs. League Average', fontweight='bold')
    
    # Vertical line for scheduling reforms in 2017
    ax.axvline(2017, color='gray', linewidth=0.8)
    ylim = ax.get_ylim()
    ax.text(2017 + 0.1, ylim[1] * 0.95, 'Scheduling reforms\n(earlier start)',
            va='top', fontsize=8)
    
    ax.legend()
    
    fig.suptitle('B2B Schedule 2 Key Insights:\n 1.) The NBA has dramatically reduced the number of Back-to-Backs since 2014 by 27.2%.\n'
                 '2.) With OKC average Back-to-Back games becoming equal to league Back-to-Back average,\n would suggest an adjustment to the teams rest/recovery strategy.', fontsize=9)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig('b2b_trend_okc_vs_league.png', dpi=300)

    # Table output
    print(summary.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    min_idx = summary['league_avg_b2b'].idxmin()
    max_idx = summary['league_avg_b2b'].idxmax()
    min_row = summary.loc[min_idx]
    max_row = summary.loc[max_idx]
    print(f"Lowest league average: {min_row['league_avg_b2b']:.2f} in {int(min_row['season'])}")
    print(f"Highest league average: {max_row['league_avg_b2b']:.2f} in {int(max_row['season'])}")

    # Backup Terminal summary
    first_season = int(summary['season'].min())
    last_season = int(summary['season'].max())
    first_avg = summary.loc[summary['season'] == first_season, 'league_avg_b2b'].iloc[0]
    last_avg = summary.loc[summary['season'] == last_season, 'league_avg_b2b'].iloc[0]
    okc_last = summary.loc[summary['season'] == last_season, 'okc_b2b'].iloc[0]
    pct_change = (last_avg - first_avg) / first_avg * 100 if first_avg != 0 else np.nan

    print(f"Most recent season league avg B2B sets: {last_avg:.2f}")
    if np.isnan(okc_last):
        print("Most recent season OKC B2B sets: N/A")
    else:
        print(f"Most recent season OKC B2B sets: {okc_last:.2f}\n")
    print(f"Analyzing the b2b chart will provide 2 key insights:\n1.) The League avg B2B % change from {first_season} to {last_season}: {pct_change:.1f}%.\nFinding the NBA is drasticlly reducing the number of B2B games teams are playing per season.\n2.) In years past, OKC has averaged less b2b games than the rest of the league.\n However, in recent years OKC's average # of b2b games has matched the leagues average. This suggests an adjustment to rest/recovery strategy.\n")

if __name__ == '__main__':
    main()
