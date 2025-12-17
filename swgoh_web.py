#!/usr/bin/env python3
"""
SWGOH Web Interface
Flask-based web UI for SWGOH data analysis.
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv

from swgoh_api_client import SWGOHAPIClient
from swgoh_data_context import SWGOHDataContext

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')

# Data directory (local to project)
DATA_DIR = Path(__file__).parent / 'data'
DATA_DIR.mkdir(exist_ok=True)

TW_LOGS_FILE = DATA_DIR / 'tw_logs.json'
TW_LEADERBOARD_FILE = DATA_DIR / 'tw_leaderboard.json'
GUILD_DATA_FILE = DATA_DIR / 'guild_data.json'
METADATA_FILE = DATA_DIR / 'metadata.json'

# Configuration
GUILD_ID = os.getenv('SWGOH_GUILD_ID', 'BQ4f8IJyRma4IWSSCurp4Q')
ALLY_CODE = os.getenv('SWGOH_ALLY_CODE', '657146191')
API_KEY = os.getenv('SWGOH_API_KEY')
DISCORD_ID = os.getenv('SWGOH_DISCORD_ID')


def load_metadata():
    """Load metadata from file."""
    if METADATA_FILE.exists():
        try:
            with open(METADATA_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load metadata: {e}")

    return {
        'tw_logs_last_refresh': None,
        'tw_leaderboard_last_refresh': None,
        'guild_roster_last_refresh': None,
    }


def save_metadata(metadata):
    """Save metadata to file."""
    try:
        with open(METADATA_FILE, 'w') as f:
            json.dump(metadata, f, indent=2)
    except Exception as e:
        logger.error(f"Failed to save metadata: {e}")


def format_timestamp(timestamp_str):
    """Format timestamp for display."""
    if not timestamp_str:
        return "Never"

    try:
        dt = datetime.fromisoformat(timestamp_str)
        return dt.strftime("%Y-%m-%d %I:%M %p")
    except Exception:
        return "Unknown"


def get_api_client():
    """Get API client instance."""
    if not API_KEY or not DISCORD_ID:
        return None
    return SWGOHAPIClient(API_KEY, DISCORD_ID)


@app.route('/')
def index():
    """Main dashboard page."""
    metadata = load_metadata()

    return render_template('index.html',
        tw_logs_refreshed=format_timestamp(metadata.get('tw_logs_last_refresh')),
        guild_roster_refreshed=format_timestamp(metadata.get('guild_roster_last_refresh')),
        tw_logs_exists=TW_LOGS_FILE.exists(),
        guild_data_exists=GUILD_DATA_FILE.exists(),
        api_configured=bool(API_KEY and DISCORD_ID)
    )


@app.route('/api/refresh/tw-logs', methods=['POST'])
def refresh_tw_logs():
    """Refresh TW logs and leaderboard from API."""
    client = get_api_client()
    if not client:
        return jsonify({'success': False, 'error': 'API credentials not configured'}), 400

    errors = []
    metadata = load_metadata()

    # Fetch TW logs
    try:
        data = client.get_tw_logs(ALLY_CODE)
        with open(TW_LOGS_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        metadata['tw_logs_last_refresh'] = datetime.now().isoformat()
    except Exception as e:
        logger.error(f"Failed to refresh TW logs: {e}")
        errors.append(f"TW logs: {e}")

    # Fetch TW leaderboard
    try:
        data = client.get_tw_leaderboard(ALLY_CODE)
        with open(TW_LEADERBOARD_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        metadata['tw_leaderboard_last_refresh'] = datetime.now().isoformat()
    except Exception as e:
        logger.error(f"Failed to refresh TW leaderboard: {e}")
        errors.append(f"TW leaderboard: {e}")

    save_metadata(metadata)

    if errors:
        return jsonify({
            'success': False,
            'error': '; '.join(errors),
            'timestamp': format_timestamp(metadata.get('tw_logs_last_refresh'))
        }), 500

    return jsonify({
        'success': True,
        'timestamp': format_timestamp(metadata['tw_logs_last_refresh']),
        'message': 'TW data refreshed successfully'
    })


@app.route('/api/refresh/guild-roster', methods=['POST'])
def refresh_guild_roster():
    """Refresh guild roster from API."""
    client = get_api_client()
    if not client:
        return jsonify({'success': False, 'error': 'API credentials not configured'}), 400

    try:
        data = client.get_guild(GUILD_ID)

        if data.get('code') != 0:
            error_msg = data.get('message', 'Unknown error')
            return jsonify({'success': False, 'error': f'API Error: {error_msg}'}), 400

        with open(GUILD_DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)

        metadata = load_metadata()
        metadata['guild_roster_last_refresh'] = datetime.now().isoformat()
        save_metadata(metadata)

        # Get member count
        events = data.get('events', {})
        if isinstance(events, list) and len(events) > 0:
            guild = events[0].get('guild', {})
        elif isinstance(events, dict):
            guild = events.get('guild', {})
        else:
            guild = {}

        members = guild.get('member', [])

        return jsonify({
            'success': True,
            'timestamp': format_timestamp(metadata['guild_roster_last_refresh']),
            'member_count': len(members),
            'message': f'Guild roster refreshed successfully ({len(members)} members)'
        })

    except Exception as e:
        logger.error(f"Failed to refresh guild roster: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/reports')
def reports():
    """Reports page."""
    if not TW_LOGS_FILE.exists():
        return render_template('reports.html', no_data=True)

    return render_template('reports.html', no_data=False)


@app.route('/api/reports/<report_type>')
def get_report(report_type):
    """Get a specific report."""
    if not TW_LOGS_FILE.exists():
        return jsonify({'success': False, 'error': 'No TW logs found. Please refresh data first.'}), 400

    try:
        context = SWGOHDataContext(guild_id=GUILD_ID)
        if not context.load_tw_logs(str(TW_LOGS_FILE)):
            return jsonify({'success': False, 'error': 'Failed to load TW logs'}), 500

        # Load guild data if available
        if GUILD_DATA_FILE.exists():
            context.load_guild_data(str(GUILD_DATA_FILE))

        # Load leaderboard data if available (for accurate banner totals)
        if TW_LEADERBOARD_FILE.exists():
            context.load_leaderboard_data(str(TW_LEADERBOARD_FILE))

        if report_type == 'tw-summary':
            from swgoh_api_client import analyze_tw_logs, get_attack_summary

            client = get_api_client()
            our_df, opponent_df, our_defeats, opponent_defeats, our_guild_name, opponent_guild_name = analyze_tw_logs(
                str(TW_LOGS_FILE), GUILD_ID, None, client
            )
            our_summary = get_attack_summary(our_df, our_defeats)
            opponent_summary = get_attack_summary(opponent_df, opponent_defeats)

            # Update attack banners from leaderboard (authoritative source)
            if context.leaderboard_data and GUILD_DATA_FILE.exists():
                context.load_guild_data(str(GUILD_DATA_FILE))
                lb_banners = context.get_leaderboard_banners()
                if lb_banners:
                    import pandas as pd
                    players_in_summary = set(our_summary['attacker_name'].tolist()) if not our_summary.empty else set()

                    # Update existing players with leaderboard data
                    if not our_summary.empty:
                        for idx, row in our_summary.iterrows():
                            player_name = row['attacker_name']
                            if player_name in lb_banners:
                                lb_attack = lb_banners[player_name]['attack']
                                if lb_attack > row['total_banners']:
                                    our_summary.at[idx, 'total_banners'] = lb_attack
                                    # Recalculate avg_banners based on attacks count
                                    attacks_str = row['attacks']
                                    total_attacks = int(attacks_str.split('/')[1]) if '/' in attacks_str else int(attacks_str)
                                    if total_attacks > 0:
                                        our_summary.at[idx, 'avg_banners'] = round(lb_attack / total_attacks, 2)

                    # Add players from leaderboard who aren't in logs
                    new_rows = []
                    for player_name, lb_data in lb_banners.items():
                        if player_name not in players_in_summary and lb_data['attack'] > 0:
                            new_rows.append({
                                'attacker_id': '',
                                'attacker_name': player_name,
                                'attacks': '?',  # Unknown from logs
                                'total_banners': lb_data['attack'],
                                'avg_banners': 0,
                                'avg_squad_power': 0
                            })
                    if new_rows:
                        our_summary = pd.concat([our_summary, pd.DataFrame(new_rows)], ignore_index=True)

                    # Re-sort by total banners
                    our_summary = our_summary.sort_values('total_banners', ascending=False)

            # Get guild info from leaderboard data (has both names and IDs)
            our_guild_id = GUILD_ID
            opponent_guild_id = None
            if context.leaderboard_data:
                home = context.leaderboard_data.get('homeGuildProfile', {})
                away = context.leaderboard_data.get('awayGuildProfile', {})
                # Determine which is our guild and which is opponent
                if home.get('id') == GUILD_ID:
                    our_guild_name = home.get('name', our_guild_name)
                    opponent_guild_name = away.get('name', 'Opponent Guild')
                    opponent_guild_id = away.get('id')
                else:
                    our_guild_name = away.get('name', our_guild_name)
                    opponent_guild_name = home.get('name', 'Opponent Guild')
                    opponent_guild_id = home.get('id')
            elif not opponent_df.empty and 'guild_id' in opponent_df.columns:
                # Fallback: extract opponent guild ID from attack data
                opponent_guild_id = opponent_df['guild_id'].iloc[0]

            return jsonify({
                'success': True,
                'our_guild': {
                    'name': our_guild_name,
                    'id': our_guild_id,
                    'total_attacks': len(our_df),
                    'unique_players': our_summary['attacker_name'].nunique() if not our_summary.empty else 0,
                    'total_banners': float(our_summary['total_banners'].sum()) if not our_summary.empty else 0,
                    'players': our_summary.to_dict('records') if not our_summary.empty else []
                },
                'opponent_guild': {
                    'name': opponent_guild_name,
                    'id': opponent_guild_id,
                    'total_attacks': len(opponent_df),
                    'unique_players': opponent_summary['attacker_name'].nunique() if not opponent_summary.empty else 0,
                    'total_banners': float(opponent_summary['total_banners'].sum()) if not opponent_summary.empty else 0,
                    'players': opponent_summary.to_dict('records') if not opponent_summary.empty else []
                }
            })

        elif report_type == 'leader-stats':
            summary = context.get_tw_summary()

            return jsonify({
                'success': True,
                'enemy_leaders': summary.get('defending_leaders_we_faced', []),
                'our_leaders': summary.get('our_defending_leaders', []),
                'guild_name': summary.get('guild_name', 'Unknown'),
                'total_attacks': summary.get('total_attacks', 0),
                'opponent_total_attacks': summary.get('opponent_stats', {}).get('total_attacks', 0)
            })

        elif report_type == 'defense-stats':
            summary = context.get_tw_summary()
            defense_contributors = summary.get('defense_contributors', [])

            return jsonify({
                'success': True,
                'contributors': defense_contributors,  # Show all contributors
                'total_players': len(defense_contributors),
                'total_squads': sum(d['squads_deployed'] for d in defense_contributors)
            })

        elif report_type == 'participation':
            report = context.get_participation_report(min_banners=50, min_attacks=1)

            return jsonify({
                'success': True,
                'total_players': report['total_players'],
                'players_who_attacked': report['players_who_attacked'],
                'players_who_defended': report['players_who_defended'],
                'min_banners_threshold': report['min_banners_threshold'],
                'underperformers': report.get('underperformers', []),
                'non_participants': report.get('non_participants', []),
                'all_participants': report.get('all_participants', [])
            })

        else:
            return jsonify({'success': False, 'error': 'Unknown report type'}), 400

    except Exception as e:
        logger.error(f"Error generating report: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/ai-query')
def ai_query_page():
    """AI query page."""
    if not TW_LOGS_FILE.exists():
        return render_template('ai_query.html', no_data=True)

    return render_template('ai_query.html', no_data=False)


@app.route('/api/ai/query', methods=['POST'])
def ai_query():
    """Process AI query."""
    if not TW_LOGS_FILE.exists():
        return jsonify({'success': False, 'error': 'No TW logs found. Please refresh data first.'}), 400

    data = request.json
    query = data.get('query', '').strip()

    if not query:
        return jsonify({'success': False, 'error': 'Query is required'}), 400

    try:
        from swgoh_ai_analyzer import create_analyzer

        provider = os.getenv('DEFAULT_AI_PROVIDER', 'openai')

        analyzer = create_analyzer(
            data_file=str(TW_LOGS_FILE),
            provider=provider,
            guild_id=GUILD_ID
        )

        response = analyzer.query(query)

        return jsonify({
            'success': True,
            'response': response,
            'provider': provider
        })

    except Exception as e:
        logger.error(f"Error processing AI query: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    """AI chat endpoint with conversation history."""
    if not TW_LOGS_FILE.exists():
        return jsonify({'success': False, 'error': 'No TW logs found. Please refresh data first.'}), 400

    data = request.json
    message = data.get('message', '').strip()
    action = data.get('action', 'chat')  # chat, clear, history

    try:
        from swgoh_ai_analyzer import create_analyzer

        # Get or create analyzer in session
        if 'analyzer_id' not in session:
            session['analyzer_id'] = datetime.now().isoformat()

        provider = os.getenv('DEFAULT_AI_PROVIDER', 'openai')

        analyzer = create_analyzer(
            data_file=str(TW_LOGS_FILE),
            provider=provider,
            guild_id=GUILD_ID
        )

        if action == 'clear':
            analyzer.clear_history()
            return jsonify({'success': True, 'message': 'History cleared'})

        elif action == 'history':
            history = analyzer.get_history()
            return jsonify({'success': True, 'history': history})

        else:  # chat
            if not message:
                return jsonify({'success': False, 'error': 'Message is required'}), 400

            response = analyzer.chat(message)

            return jsonify({
                'success': True,
                'response': response,
                'provider': provider
            })

    except Exception as e:
        logger.error(f"Error in AI chat: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/roster')
def roster():
    """Guild roster page."""
    if not GUILD_DATA_FILE.exists():
        return render_template('roster.html', no_data=True)

    return render_template('roster.html', no_data=False)


@app.route('/api/roster')
def get_roster():
    """Get guild roster data."""
    if not GUILD_DATA_FILE.exists():
        return jsonify({'success': False, 'error': 'No guild data found. Please refresh roster first.'}), 400

    try:
        with open(GUILD_DATA_FILE, 'r') as f:
            data = json.load(f)

        # Extract guild info and members
        events = data.get('events', {})
        if isinstance(events, list) and len(events) > 0:
            guild = events[0].get('guild', {})
        elif isinstance(events, dict):
            guild = events.get('guild', {})
        else:
            guild = {}

        profile = guild.get('profile', {})
        guild_name = profile.get('name', 'Unknown Guild')
        guild_gp = profile.get('guildGalacticPower', 0)
        members = guild.get('member', [])

        # Process members
        roster_data = []
        for member in members:
            # Convert GP values from strings to integers (API returns them as strings)
            galactic_power = member.get('galacticPower', 0)
            character_gp = member.get('characterGalacticPower', 0)
            ship_gp = member.get('shipGalacticPower', 0)

            # Handle both string and int values from API
            if isinstance(galactic_power, str):
                galactic_power = int(galactic_power) if galactic_power else 0
            if isinstance(character_gp, str):
                character_gp = int(character_gp) if character_gp else 0
            if isinstance(ship_gp, str):
                ship_gp = int(ship_gp) if ship_gp else 0

            roster_data.append({
                'player_name': member.get('playerName', ''),
                'player_level': member.get('playerLevel', 0),
                'galactic_power': galactic_power,
                'character_gp': character_gp,
                'ship_gp': ship_gp,
                'member_level': member.get('memberLevel', 0),
                'member_level_name': get_member_level_name(member.get('memberLevel', 0)),
                'guild_join_time': member.get('guildJoinTime', 0),
                'last_activity_time': member.get('lastActivityTime', 0),
            })

        # Sort by GP descending
        roster_data.sort(key=lambda x: x['galactic_power'], reverse=True)

        return jsonify({
            'success': True,
            'guild_name': guild_name,
            'guild_gp': guild_gp,
            'member_count': len(roster_data),
            'members': roster_data
        })

    except Exception as e:
        logger.error(f"Error loading roster: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


def get_member_level_name(level):
    """Get member level name from level number."""
    # SWGOH API memberLevel values:
    # 2 = Member
    # 3 = Officer
    # 4 = Leader (Guild Master)
    levels = {
        2: 'Member',
        3: 'Officer',
        4: 'Leader'
    }
    return levels.get(level, 'Unknown')


@app.route('/settings')
def settings():
    """Settings page."""
    return render_template('settings.html',
        guild_id=GUILD_ID,
        ally_code=ALLY_CODE,
        ai_provider=os.getenv('DEFAULT_AI_PROVIDER', 'openai'),
        data_dir=str(DATA_DIR),
        api_configured=bool(API_KEY and DISCORD_ID)
    )


def main():
    """Run the Flask development server."""
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    print("\n" + "=" * 80)
    print(" " * 20 + "SWGOH WEB INTERFACE")
    print("=" * 80)
    print()
    print(f"  🌐 Server starting on http://localhost:{port}")
    print(f"  📁 Data directory: {DATA_DIR}")
    print(f"  🔑 API configured: {'Yes' if API_KEY and DISCORD_ID else 'No'}")
    print()
    print("  Press CTRL+C to stop the server")
    print("=" * 80 + "\n")

    app.run(host='0.0.0.0', port=port, debug=debug)


if __name__ == '__main__':
    main()
