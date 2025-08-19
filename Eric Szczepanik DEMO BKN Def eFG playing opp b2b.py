import pandas as pd

# importing data from the file locations (only schedule.csv is needed for the counter)
schedule = pd.read_csv("Datasets/schedule.csv")
draft_schedule = pd.read_csv("Datasets/schedule_24_partial.csv")
locations = pd.read_csv("Datasets/locations.csv")
game_data = pd.read_csv("Datasets/team_game_data.csv")
print("Data has been read.")
# Confirmed all of the files have been read.

# 1. Filter for the 2023 season
season_2023 = game_data[game_data["season"] == 2023]

# 2. Remove rows where offensive team is 'BKN'
season_2023_no_bkn = season_2023[season_2023["off_team"] != "BKN"]

# 3. Sum of two-point field goals made
All_2_pt_FG_Made = season_2023_no_bkn["fg2made"].sum()
#print("All_2_pt_FG_Made:", All_2_pt_FG_Made)

# 4. Sum of three-point field goals made
All_3_pt_FG_Made = season_2023_no_bkn["fg3made"].sum()
#print("All_3_pt_FG_Made:", All_3_pt_FG_Made)

# 5. Sum of two-point field goal attempts
All_2_pt_FG_Attempted = season_2023_no_bkn["fg2attempted"].sum()
#print("All_2_pt_FG_Attempted:", All_2_pt_FG_Attempted)

# 6. Sum of three-point field goal attempts
All_3_pt_FG_Attempted = season_2023_no_bkn["fg3attempted"].sum()
#print("All_3_pt_FG_Attempted:", All_3_pt_FG_Attempted)

# 7. Total field goal attempts
Total_Team_Attempted = All_2_pt_FG_Attempted + All_3_pt_FG_Attempted
#print("Total_Team_Attempted:", Total_Team_Attempted)

# 8. Defensive effective field goal percentage
Defensive_eFG_Percentage = (
    All_2_pt_FG_Made + 0.5 * All_3_pt_FG_Made
) / Total_Team_Attempted
print(f"BKN Defensive eFG%: {Defensive_eFG_Percentage:.2%}")

# ------------------------- Second part of trying to find when an team is on a b2b game.... ---------------------- #

# Convert gamedate to datetime for back-to-back calculation
game_data["gamedate"] = pd.to_datetime(game_data["gamedate"])

# 1. Filter again for the 2023 season
season_2023 = game_data[game_data["season"] == 2023]

# 2. Determine if the offensive team is on the second night of a back-to-back
season_2023 = season_2023.sort_values(["off_team", "gamedate"])
season_2023["prev_gamedate"] = season_2023.groupby("off_team")["gamedate"].shift(1)
season_2023["is_b2b"] = (season_2023["gamedate"] - season_2023["prev_gamedate"]).dt.days == 1

# 3. Filter for games where Brooklyn is the defensive team and the opponent is on a back-to-back
bkn_opponent_b2b = season_2023[(season_2023["def_team"] == "BKN") & (season_2023["is_b2b"])]

# 4. Sum of two-point field goals made again
All_2_pt_FG_Made = bkn_opponent_b2b["fg2made"].sum()
#print("All_2_pt_FG_Made:", All_2_pt_FG_Made)

# 5. Sum of three-point field goals made again
All_3_pt_FG_Made = bkn_opponent_b2b["fg3made"].sum()
#print("All_3_pt_FG_Made:", All_3_pt_FG_Made)

# 6. Sum of two-point field goal attempts again
All_2_pt_FG_Attempted = bkn_opponent_b2b["fg2attempted"].sum()
#print("All_2_pt_FG_Attempted:", All_2_pt_FG_Attempted)

# 7. Sum of three-point field goal attempts again
All_3_pt_FG_Attempted = bkn_opponent_b2b["fg3attempted"].sum()
#print("All_3_pt_FG_Attempted:", All_3_pt_FG_Attempted)

# 8. Total field goal attempts again
Total_Team_Attempted = All_2_pt_FG_Attempted + All_3_pt_FG_Attempted
#print("Total_Team_Attempted:", Total_Team_Attempted)

# 9. Defensive effective field goal percentage again
Defensive_eFG_Percentage = (
    All_2_pt_FG_Made + 0.5 * All_3_pt_FG_Made
) / Total_Team_Attempted
print(f"When opponent is on a b2b: {Defensive_eFG_Percentage:.2%}")