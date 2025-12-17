#!/usr/bin/env python3
"""Quick test to check defense contributors data."""

from swgoh_data_context import SWGOHDataContext
from pathlib import Path
import os

# Load environment
from dotenv import load_dotenv
load_dotenv()

GUILD_ID = os.getenv('SWGOH_GUILD_ID', 'BQ4f8IJyRma4IWSSCurp4Q')
DATA_DIR = Path(__file__).parent / 'data'
TW_LOGS_FILE = DATA_DIR / 'tw_logs.json'

# Create context and load data
context = SWGOHDataContext(guild_id=GUILD_ID)
context.load_tw_logs(str(TW_LOGS_FILE))

# Get defense contributors
summary = context.get_tw_summary()
defense_contributors = summary.get('defense_contributors', [])

print(f"Total defense contributors: {len(defense_contributors)}")
print("\nAll defense contributors:")
print("=" * 80)

for idx, player in enumerate(defense_contributors, 1):
    print(f"{idx}. {player['player_name']}: {player['squads_deployed']} squads, "
          f"{player['holds']} holds, {player['hold_rate']:.1f}% hold rate")

# Check if devnull is in the list
devnull_found = False
for player in defense_contributors:
    if 'devnull' in player['player_name'].lower():
        devnull_found = True
        print(f"\n\ndevnull FOUND:")
        print(f"  Player: {player['player_name']}")
        print(f"  Squads: {player['squads_deployed']}")
        print(f"  Holds: {player['holds']}")
        print(f"  Hold Rate: {player['hold_rate']:.1f}%")
        print(f"  Position in list: {defense_contributors.index(player) + 1}")
        break

if not devnull_found:
    print("\n\ndevnull NOT FOUND in defense contributors!")
    print("\nSearching for similar names:")
    for player in defense_contributors:
        if 'dev' in player['player_name'].lower() or 'null' in player['player_name'].lower():
            print(f"  - {player['player_name']}")
