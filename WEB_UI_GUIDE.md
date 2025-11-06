<!-- FILE: /Users/stevegiralt/code/swgoh/WEB_UI_GUIDE.md -->
# SWGOH Data Analyzer - Web UI Guide

## Overview

The SWGOH Data Analyzer now includes a modern web interface built with Flask and Tailwind CSS. This provides an easy-to-use, browser-based alternative to the command-line menu system.

## Quick Start

### 1. Install Dependencies

```bash
pip install flask
```

All other dependencies (pandas, requests, etc.) should already be installed from the main application.

### 2. Launch the Web Server

**Option A: Using the launcher script (recommended)**
```bash
./run_web.sh
```

**Option B: Direct Python execution**
```bash
python swgoh_web.py
```

### 3. Access the Web Interface

Open your browser and navigate to:
```
http://localhost:5000
```

## Features

### 📊 Dashboard

The main dashboard provides:
- **Data Status Cards**: Shows when TW logs and guild roster were last refreshed
- **One-Click Refresh**: Refresh data directly from the web interface
- **Quick Actions**: Navigate to reports, AI query, and settings

### 📈 Reports

Four comprehensive report types:

1. **Attack Summary**
   - View offensive performance for both guilds
   - Per-player statistics (attacks, banners, efficiency)
   - Side-by-side guild comparison

2. **Leader Stats**
   - Enemy defending leaders you attacked
   - Your defending leaders opponent attacked
   - Win rates, hold rates, and banner averages
   - Color-coded hold rate indicators

3. **Defense Stats**
   - Defense contributors and deployment counts
   - Squad power levels
   - Hold rates and performance metrics
   - Banners given up to attackers

4. **Participation Report**
   - Comprehensive participation tracking
   - Underperformers identification
   - Non-participants list
   - Full participation table with offensive and defensive contributions

### 🤖 AI Query

Two modes for AI-powered analysis:

**Single Query Mode:**
- Ask one-off questions about your data
- Pre-filled example questions
- Quick answers without conversation context

**Chat Mode:**
- Interactive conversation with AI
- Context-aware responses
- Clear history option
- Continuous conversation flow

### ⚙️ Settings

View current configuration:
- Guild ID and ally code
- AI provider selection
- Data directory location
- API status
- Configuration instructions

## Architecture

### Tech Stack

- **Backend**: Flask (Python web framework)
- **Frontend**: Tailwind CSS (utility-first CSS framework)
- **Data Layer**: Same caching system as CLI (`~/.swgoh_data/`)
- **API Integration**: Uses existing `swgoh_api_client.py` and `swgoh_data_context.py`

### File Structure

```
swgoh/
├── swgoh_web.py              # Flask application
├── templates/                 # HTML templates
│   ├── base.html             # Base template with navigation
│   ├── index.html            # Dashboard
│   ├── reports.html          # Reports page
│   ├── ai_query.html         # AI query interface
│   └── settings.html         # Settings page
├── static/                    # Static assets (empty - using CDN)
├── run_web.sh                # Web server launcher
└── WEB_UI_GUIDE.md           # This file
```

### Data Flow

```
User Browser
    ↓
Flask Routes (swgoh_web.py)
    ↓
API Client / Data Context
    ↓
Cached Data (~/.swgoh_data/)
```

## Configuration

### Environment Variables

The web interface uses the same `.env` configuration:

```bash
# Required
SWGOH_API_KEY=your_api_key_here
SWGOH_DISCORD_ID=your_discord_id_here

# Optional
SWGOH_GUILD_ID=BQ4f8IJyRma4IWSSCurp4Q
SWGOH_ALLY_CODE=657146191
DEFAULT_AI_PROVIDER=openai

# Web-specific (optional)
FLASK_PORT=5000
FLASK_DEBUG=False
FLASK_SECRET_KEY=your-secret-key
```

### Port Configuration

Change the port by setting the `FLASK_PORT` environment variable:

```bash
export FLASK_PORT=8080
python swgoh_web.py
```

### Debug Mode

Enable Flask debug mode for development:

```bash
export FLASK_DEBUG=True
python swgoh_web.py
```

**Warning**: Never enable debug mode in production!

## API Endpoints

The web interface provides these REST API endpoints:

### Data Refresh

```
POST /api/refresh/tw-logs
POST /api/refresh/guild-roster
```

Response:
```json
{
  "success": true,
  "timestamp": "2025-11-05 05:13 PM",
  "message": "Data refreshed successfully"
}
```

### Reports

```
GET /api/reports/tw-summary
GET /api/reports/leader-stats
GET /api/reports/defense-stats
GET /api/reports/participation
```

Response:
```json
{
  "success": true,
  "...": "report-specific data"
}
```

### AI Query

```
POST /api/ai/query
Body: {"query": "Who was our top performer?"}
```

Response:
```json
{
  "success": true,
  "response": "AI response text",
  "provider": "openai"
}
```

### AI Chat

```
POST /api/ai/chat
Body: {"message": "text", "action": "chat|clear|history"}
```

Response:
```json
{
  "success": true,
  "response": "AI response text"
}
```

## Usage Tips

### Refreshing Data

1. **Before analyzing a new TW**: Click "Refresh TW Logs" on the dashboard
2. **For participation reports**: Also refresh the guild roster
3. **Check timestamps**: Timestamps on the dashboard show data freshness

### Viewing Reports

1. Navigate to the **Reports** page
2. Click the tab for the report you want to view
3. Reports load dynamically without page refresh
4. All data is presented in sortable tables

### Using AI Query

**For quick questions:**
1. Select "Single Query" mode
2. Type your question or click an example
3. Click "Ask" and wait for response

**For exploration:**
1. Select "Chat Mode"
2. Ask multiple related questions
3. AI remembers conversation context
4. Clear history to start fresh

### Mobile Access

The web interface is fully responsive and works on mobile devices. Access it from your phone by:

1. Find your computer's IP address
2. Access `http://YOUR_IP:5000` from mobile browser
3. Ensure both devices are on the same network

## Comparison: Web UI vs CLI Menu

| Feature | Web UI | CLI Menu |
|---------|--------|----------|
| **Interface** | Browser-based | Terminal-based |
| **Data Refresh** | Click buttons | Menu options |
| **Reports** | Tabbed interface | Sequential display |
| **AI Query** | Form + Chat | Interactive prompts |
| **Multi-User** | Yes (shared server) | No (single user) |
| **Remote Access** | Yes (via network) | No (local only) |
| **Data Storage** | Shared cache | Shared cache |

Both interfaces use the same cached data, so you can switch between them freely.

## Troubleshooting

### Port Already in Use

If you see "Address already in use":

```bash
# Find process using port 5000
lsof -i :5000

# Kill the process or use a different port
export FLASK_PORT=8080
python swgoh_web.py
```

### API Credentials Not Found

Ensure your `.env` file exists and contains:
```
SWGOH_API_KEY=...
SWGOH_DISCORD_ID=...
```

### Reports Not Loading

1. Check that TW logs have been refreshed (dashboard shows timestamp)
2. Open browser console (F12) to check for JavaScript errors
3. Verify the Flask server is running and accessible

### AI Features Not Working

1. Ensure you have AI provider credentials:
   - OpenAI: `OPENAI_API_KEY` in `.env`
   - Anthropic: `ANTHROPIC_API_KEY` in `.env`
   - Google: `GOOGLE_API_KEY` in `.env`

2. Check `DEFAULT_AI_PROVIDER` matches your configured provider

3. Ensure `swgoh_ai_analyzer.py` module is present

### Styling Looks Broken

The web UI uses Tailwind CSS from a CDN. If styling appears broken:
1. Check your internet connection
2. Try refreshing the page (Ctrl+F5 / Cmd+Shift+R)
3. Check browser console for CDN loading errors

## Development

### Adding New Reports

1. Add endpoint to `swgoh_web.py`:
```python
@app.route('/api/reports/my-report')
def get_my_report():
    # Process and return data
    return jsonify({'success': True, 'data': ...})
```

2. Add tab to `reports.html`:
```html
<button onclick="loadReport('my-report')">My Report</button>
```

3. Add render function in JavaScript:
```javascript
function renderMyReport(data) {
    // Render the report
}
```

### Customizing Styles

Edit templates to modify Tailwind classes:

```html
<!-- Change button color from blue to green -->
<button class="bg-green-600 hover:bg-green-700">
  Click Me
</button>
```

Tailwind documentation: https://tailwindcss.com/docs

### Adding New Pages

1. Create route in `swgoh_web.py`
2. Create template in `templates/`
3. Extend `base.html` for consistent navigation
4. Add navigation link to `base.html`

## Production Deployment

**Warning**: This is a development server. For production use:

1. **Use a production WSGI server** (Gunicorn, uWSGI)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 swgoh_web:app
```

2. **Set a secure secret key**
```bash
export FLASK_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

3. **Disable debug mode**
```bash
export FLASK_DEBUG=False
```

4. **Use HTTPS** with a reverse proxy (nginx, Apache)

5. **Implement authentication** if exposing to the internet

## Recent Updates

### AI Context Improvements

The AI analyzer now includes comprehensive participation data in its context:

- **Full Guild Roster**: Automatically loads guild data to identify all members
- **Participation Tracking**:
  - Total guild members
  - Players who attacked (offensive participation)
  - Players who deployed defense (defensive participation)
  - Non-participants by name
  - Underperformers with details
- **Accurate Calculations**: AI correctly distinguishes between:
  - Total participants (anyone who attacked OR defended)
  - Attackers only (offensive participation)
  - Defenders only (defensive participation)

This enables accurate answers to questions like:
- "Who were our non-participants?"
- "What's our participation rate?"
- "How many people participated?"

## Next Steps

- Explore the [MENU_GUIDE.md](MENU_GUIDE.md) for CLI menu documentation
- Check [AI_QA_PROJECT.md](AI_QA_PROJECT.md) for project background
- See main [README.md](README.md) for general usage

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Flask and Tailwind documentation
3. Examine browser console for errors
4. Check Flask server logs

Enjoy the web interface!
