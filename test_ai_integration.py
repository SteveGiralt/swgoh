#!/usr/bin/env python3
"""
Test script for verifying AI integration

Tests basic functionality of the AI analyzer without making actual API calls.
"""

import sys
import os
from pathlib import Path

# Test imports
print("Testing imports...")
try:
    from swgoh_data_context import SWGOHDataContext
    print("✓ swgoh_data_context imported successfully")
except ImportError as e:
    print(f"✗ Failed to import swgoh_data_context: {e}")
    sys.exit(1)

try:
    from swgoh_prompts import (
        get_single_query_prompt,
        get_chat_prompt,
        format_tw_summary,
        TW_DOMAIN_KNOWLEDGE
    )
    print("✓ swgoh_prompts imported successfully")
except ImportError as e:
    print(f"✗ Failed to import swgoh_prompts: {e}")
    sys.exit(1)

try:
    from swgoh_ai_analyzer import SWGOHAIAnalyzer, AIProvider, create_analyzer
    print("✓ swgoh_ai_analyzer imported successfully")
except ImportError as e:
    print(f"✗ Failed to import swgoh_ai_analyzer: {e}")
    sys.exit(1)

# Test prompt templates
print("\nTesting prompt templates...")
try:
    single_prompt = get_single_query_prompt()
    print(f"✓ Single query prompt created: {type(single_prompt).__name__}")

    chat_prompt = get_chat_prompt()
    print(f"✓ Chat prompt created: {type(chat_prompt).__name__}")
except Exception as e:
    print(f"✗ Failed to create prompt templates: {e}")
    sys.exit(1)

# Test data context (without loading actual data)
print("\nTesting data context...")
try:
    context = SWGOHDataContext()
    print(f"✓ Data context created with guild: {context.guild_name}")

    # Test with empty data
    summary = context.get_tw_summary()
    print(f"✓ TW summary generated (empty data): {summary}")

    # Test formatting
    formatted = format_tw_summary(summary)
    print(f"✓ Summary formatted: {len(formatted)} characters")
except Exception as e:
    print(f"✗ Failed to test data context: {e}")
    sys.exit(1)

# Test AI provider enum
print("\nTesting AI provider configuration...")
try:
    provider = AIProvider.ANTHROPIC
    print(f"✓ Anthropic provider: {provider.value}")

    provider = AIProvider.GOOGLE
    print(f"✓ Google provider: {provider.value}")
except Exception as e:
    print(f"✗ Failed to test AI providers: {e}")
    sys.exit(1)

print("\n" + "="*50)
print("All basic integration tests passed! ✓")
print("="*50)

# Test leaderboard integration
print("\n" + "="*50)
print("Testing TW Leaderboard Integration")
print("="*50)

from dotenv import load_dotenv
load_dotenv()

DATA_DIR = Path(__file__).parent / 'data'
TW_LOGS_FILE = DATA_DIR / 'tw_logs.json'
TW_LEADERBOARD_FILE = DATA_DIR / 'tw_leaderboard.json'
GUILD_DATA_FILE = DATA_DIR / 'guild_data.json'
GUILD_ID = os.getenv('SWGOH_GUILD_ID')

def test_leaderboard_integration():
    """Test that leaderboard data is being used for accurate banner totals."""
    # Check required files exist
    if not TW_LOGS_FILE.exists():
        print(f"SKIP: TW logs file not found: {TW_LOGS_FILE}")
        return None

    if not GUILD_DATA_FILE.exists():
        print(f"SKIP: Guild data file not found: {GUILD_DATA_FILE}")
        return None

    if not TW_LEADERBOARD_FILE.exists():
        print(f"SKIP: Leaderboard file not found: {TW_LEADERBOARD_FILE}")
        return None

    print("✓ All data files found")

    # Load data context
    context = SWGOHDataContext(guild_id=GUILD_ID)

    if not context.load_tw_logs(str(TW_LOGS_FILE)):
        print("ERROR: Failed to load TW logs")
        return False
    print("✓ TW logs loaded")

    if not context.load_guild_data(str(GUILD_DATA_FILE)):
        print("ERROR: Failed to load guild data")
        return False
    print("✓ Guild data loaded")

    if not context.load_leaderboard_data(str(TW_LEADERBOARD_FILE)):
        print("ERROR: Failed to load leaderboard data")
        return False
    print("✓ Leaderboard data loaded")

    # Get leaderboard banners
    leaderboard_banners = context.get_leaderboard_banners()
    print(f"✓ Leaderboard banners mapped for {len(leaderboard_banners)} players")

    # Check Talonia Karrde specifically
    print("\n--- Checking Talonia Karrde (expected: 1322 defense, 36 attack) ---")

    if 'Talonia Karrde' in leaderboard_banners:
        talonia = leaderboard_banners['Talonia Karrde']
        print(f"  Leaderboard values:")
        print(f"    Defense: {talonia['defense']}")
        print(f"    Attack:  {talonia['attack']}")
        print(f"    Total:   {talonia['total']}")

        if talonia['defense'] == 1322 and talonia['attack'] == 36:
            print("  ✓ Values match expected!")
        else:
            print("  ✗ Values do NOT match expected!")
            return False
    else:
        print("  ERROR: Talonia Karrde not found in leaderboard data")
        return False

    # Get participation report
    print("\n--- Checking participation report uses leaderboard data ---")

    report = context.get_participation_report()
    all_participants = report.get('all_participants', [])

    # Find Talonia in participation report
    talonia_report = None
    for p in all_participants:
        if p['player_name'] == 'Talonia Karrde':
            talonia_report = p
            break

    if talonia_report:
        print(f"  Participation report values:")
        print(f"    Defensive Banners: {talonia_report['defensive_banners']}")
        print(f"    Offensive Banners: {talonia_report['offensive_banners']}")
        print(f"    Total Banners:     {talonia_report['total_banners']}")

        if talonia_report['defensive_banners'] == 1322 and talonia_report['offensive_banners'] == 36:
            print("  ✓ Participation report uses leaderboard data correctly!")
        else:
            print("  ✗ Participation report NOT using leaderboard data!")
            return False
    else:
        print("  ERROR: Talonia Karrde not found in participation report")
        return False

    # Show top 5 participants
    print("\n--- Top 5 Participants by Total Banners ---")
    print(f"{'Player':<25} {'Defense':>10} {'Attack':>10} {'Total':>10}")
    print("-" * 60)
    for p in all_participants[:5]:
        print(f"{p['player_name']:<25} {p['defensive_banners']:>10} {p['offensive_banners']:>10} {p['total_banners']:>10}")

    return True


# Run leaderboard test
result = test_leaderboard_integration()
if result is True:
    print("\n✓ Leaderboard integration test PASSED")
elif result is False:
    print("\n✗ Leaderboard integration test FAILED")
    sys.exit(1)
else:
    print("\n- Leaderboard integration test SKIPPED (no data files)")

print("\n" + "="*50)
print("All tests completed!")
print("="*50)
