# Changelog

## 2025-12-03 - TW Leaderboard Integration Fix

### Fixed
- **Participation Report Banner Accuracy**: Fixed participation reports showing incorrect banner totals
  - Web UI, Menu System, and AI Analyzer now all load TW leaderboard data
  - Banner totals now come from authoritative leaderboard data instead of calculated values
  - Example: Talonia Karrde now correctly shows Defense=1322, Attack=36, Total=1358

### Changed
- **UI Label**: Renamed "Refresh TW Logs" button to "Refresh TW Data" to clarify it fetches both logs and leaderboard

### Technical Details
- `swgoh_web.py`: Added `context.load_leaderboard_data()` call in `get_report()` endpoint
- `swgoh_menu.py`: Added leaderboard loading in `_ensure_tw_data_loaded()`
- `swgoh_ai_analyzer.py`: Added leaderboard loading in `create_analyzer()` factory function
- `templates/index.html`: Updated button label from "Refresh TW Logs" to "Refresh TW Data"

### Data Flow
The participation report now uses this data loading sequence:
1. Load TW logs (attack/defense events)
2. Load guild data (member roster)
3. Load leaderboard data (authoritative banner totals)

When leaderboard data is available, banner totals come from the API's official counts rather than being calculated from individual events.

---

## 2025-11-05 - Web UI and AI Enhancements

### Added
- **Web UI**: Complete Flask-based web interface with Tailwind CSS
  - Dashboard with data status and one-click refresh
  - Guild Roster viewer with search, sort, and statistics
  - Interactive reports page (TW Summary, Leader Stats, Defense Stats, Participation)
  - AI Query interface with single query and chat modes
  - Settings page with configuration display
  - Responsive design for mobile and desktop

- **Menu System**: Interactive CLI menu for easy navigation
  - Data refresh with timestamp tracking
  - Reports submenu
  - AI query and chat modes
  - Settings management
  - Data caching in `data/` directory (local to project, gitignored)

### Fixed
- **AI Context - Participation Tracking**: Major improvements to AI participation analysis
  - AI analyzer now automatically loads guild roster data
  - Participation context includes complete member list
  - Non-participants correctly identified by name
  - Fixed participation calculation (Total - Non-participants, not just attackers)
  - AI now distinguishes between total participants, attackers, and defenders
  - Updated prompts to clarify participation terminology

### Technical Details
- `swgoh_web.py`: Flask application with REST API endpoints
- `swgoh_menu.py`: Interactive menu system
- `templates/`: HTML templates with Tailwind CSS styling
- `swgoh_ai_analyzer.py`: Updated to load guild data for participation tracking
- `swgoh_data_context.py`: Added participation report to TW summary context
- `swgoh_prompts.py`: Enhanced with participation section and clarified terminology

### Files Added
- `swgoh_web.py` - Web application
- `swgoh_menu.py` - CLI menu system
- `templates/` - Web UI templates (base, index, roster, reports, ai_query, settings)
- `run_web.sh` - Web server launcher
- `swgoh` - Main launcher script
- `WEB_UI_GUIDE.md` - Web UI documentation
- `MENU_GUIDE.md` - Menu system documentation
- `CHANGELOG.md` - This file

## Previous Changes

See git history for earlier development milestones.
