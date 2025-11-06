# Changelog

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
  - Data caching in `~/.swgoh_data/`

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
