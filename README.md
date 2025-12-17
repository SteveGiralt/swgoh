# SWGOH Data Analyzer

A Python client for analyzing Star Wars Galaxy of Heroes Territory Wars data using the Mhanndalorian Bot API.

## Features

- **TW Analysis**: Attack summaries, leader stats, defense stats, participation reports
- **AI-Powered Queries**: Natural language questions about your TW data
- **Multiple Interfaces**: CLI, interactive menu, and web UI
- **Data Caching**: Local caching to minimize API calls

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

### Environment Variables

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Configure these variables:

```bash
# Required - SWGOH API credentials (from Mhanndalorian Bot)
SWGOH_API_KEY=your_api_key_here
SWGOH_DISCORD_ID=your_discord_id_here

# Optional - defaults shown
SWGOH_GUILD_ID=BQ4f8IJyRma4IWSSCurp4Q
SWGOH_ALLY_CODE=657146191

# AI Provider (choose one: openai, anthropic, google)
DEFAULT_AI_PROVIDER=openai

# AI API Keys (only need one, based on provider)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AIza...

# Web UI (optional)
FLASK_PORT=5000
FLASK_DEBUG=False
FLASK_SECRET_KEY=your-secret-key
```

---

## Usage

### Option 1: Interactive Menu (Recommended)

```bash
./swgoh
# or
python swgoh_api_client.py --menu
```

**Main Menu Options:**
1. Refresh TW Logs - Fetch latest TW data from API
2. Refresh Guild Roster - Fetch guild member list
3. Run Reports - Attack summary, leader stats, defense, participation
4. AI Query - Single natural language question
5. AI Chat - Conversational analysis mode
6. Settings - Configure guild ID, ally code, AI provider

### Option 2: Web UI

```bash
./run_web.sh
# or
python swgoh_web.py
```

Open `http://localhost:5000` in your browser.

**Web Features:**
- Dashboard with data status and one-click refresh
- Interactive reports with sortable tables
- AI Query with single query and chat modes
- Settings display

### Option 3: Command Line

```bash
# Fetch TW logs
python swgoh_api_client.py --endpoint twlogs --output twlogs.json

# Analyze TW logs
python swgoh_api_client.py --endpoint analyze-tw --input-file twlogs.json

# Get guild info
python swgoh_api_client.py --endpoint guild

# Get player info
python swgoh_api_client.py --endpoint player --ally-code 657146191

# AI query
python swgoh_api_client.py --endpoint ai-query --input-file twlogs.json \
  --ai-query "Who was our top performer?"

# AI chat mode
python swgoh_api_client.py --endpoint ai-chat --input-file twlogs.json
```

---

## Reports

### TW Attack Summary
Per-player offensive statistics:
- Attack count (wins/total format: "2/3" = 2 wins out of 3 attempts)
- Total banners earned
- Average banners per attack
- Average squad power

### Leader Stats
Defending squad leader analysis:
- Which enemy leaders you attacked
- Your leaders that opponent attacked
- Win/hold rates per leader
- Banner averages

### Defense Stats
Defensive contribution tracking:
- Who deployed defenses
- Squad counts and power levels
- Hold rates
- Banners given up to attackers

### Participation Report
Guild participation analysis:
- Full participation table (offense + defense contributions)
- Underperformers (low banner earners)
- Non-participants list
- Uses leaderboard data for accurate banner totals

---

## AI Features

### Single Query Mode
Ask one-off questions:
```
"How many attacks did we make?"
"Who had the best banner efficiency?"
"Which leaders gave us the most trouble?"
```

### Chat Mode
Conversational analysis with context memory:
```
You: How many attacks did we make?
AI: 99 attacks.

You: Who had the best efficiency?
AI: Exar Kun with 19.8 average banners...

You: What about the opponent?
AI: The opponent made 103 attacks...
```

**Chat Commands:**
- `/clear` - Clear conversation history
- `/history` - Show conversation
- `/export [filename]` - Save conversation
- `/quit` - Exit chat

### Supported AI Providers
- **OpenAI** (default): gpt-4o-mini
- **Anthropic**: claude-3-5-sonnet
- **Google**: gemini-1.5-pro

---

## Data Storage

All data is cached locally in the `data/` directory:

```
data/
├── tw_logs.json        # TW attack/defense events
├── tw_leaderboard.json # Banner totals from API
├── guild_data.json     # Guild roster
└── metadata.json       # Timestamps and settings
```

The `data/` directory is gitignored.

---

## API Technical Reference

### Base URL
`https://mhanndalorianbot.work/api`

### Authenticated Endpoints (breaks EA connection)
These will disconnect your game session:
- `/twlogs` - TW logs (attacks, deployments, holds)
- `/twleaderboard` - TW leaderboard (official banner totals)
- `/tw` - Territory War data
- `/gac` - Grand Arena Championship
- `/tb` - Territory Battle data
- `/tblogs` - TB logs
- `/activeraid` - Current raid data
- `/events` - In-game events
- `/inventory` - Mods, currencies, materials
- `/leaderboard` - Arena leaderboards
- `/squadfetch` - Saved squad loadouts

### Non-Authenticated Endpoints (safe)
These do NOT break your connection:
- `/guild` - Guild data, members, profile
- `/player` - Player roster, datacrons, stats
- `/database` - Discord/allycode registry lookup

### Database Endpoint (Special Format)

The `/database` endpoint uses a different format:

**URL:** `https://mhanndalorianbot.work/api/database`

**Headers:**
```
api-key: your_api_key_here
Content-Type: application/json
```

**Body:**
```json
{
  "user": ["859194332", "123456789012345678"],
  "endpoint": "find"
}
```

**Response:**
```json
{
  "allyCode": "859194332",
  "discordId": "123456789012345678",
  "verified": true,
  "primary": true
}
```

### API Response Compression
- Use `Accept-Encoding: gzip,deflate`
- Do NOT use `br` (brotli) - causes issues
- Python `requests` handles decompression automatically

---

## Data Structure Reference

### TW Logs Event Structure

**CRITICAL - Field naming is counterintuitive:**

In `SQUAD_WIN` events:
- `info.authorId` / `info.authorName` = **THE ATTACKER** (who won)
- `warSquad.playerId` / `warSquad.playerName` = **THE DEFENDER** (who lost)

```python
# Correct parsing:
attacker_name = info.get('authorName')   # Who won the battle
defender_name = warSquad.get('playerName')  # Who was defeated
```

### Guild ID in Zone Data

```
zoneData.guildId = THE ATTACKING GUILD'S ID

If zoneData.guildId == our_guild_id:
    → Our guild is attacking

If zoneData.guildId != our_guild_id:
    → Opponent is attacking (we are defending)
```

### Event Types
- `TERRITORY_CHANNEL_ACTIVITY_CONFLICT_SQUAD_WIN` - Successful attack
- `TERRITORY_CHANNEL_ACTIVITY_CONFLICT_DEFENSE_DEPLOY` - Squad defense placement
- `TERRITORY_CHANNEL_ACTIVITY_CONFLICT_DEFENSE_FLEET_DEPLOY` - Fleet defense placement
- `EMPTY` with `squadStatus == 2` - Attack attempt

### TW Leaderboard Data

```json
{
  "data": {
    "totalBanners": [{"memberId": "...", "banners": 100}],
    "attackBanners": [{"memberId": "...", "banners": 50}],
    "defenseBanners": [{"memberId": "...", "banners": 50}],
    "rogueActions": [...]
  }
}
```

Leaderboard data provides authoritative banner totals from the API, more accurate than calculated values from logs.

---

## TW Game Mechanics

### Territory Map Layout

```
         T1    T2    T3    T4        (Back Row - 900 banners each)
              M1         M2          (Middle Row - 450 banners each)
    B1    B2    B3    B4             (Front Row - 450 banners each)
```

### Zone ID Mapping (Jakku)

| Zone ID | Name | Notes |
|---------|------|-------|
| tw_jakku01_phase01_conflict01 | T1 | Back row |
| tw_jakku01_phase01_conflict02 | B1 | Front row |
| tw_jakku01_phase02_conflict01 | T2 | Back row |
| tw_jakku01_phase02_conflict02 | B2 | Front row |
| tw_jakku01_phase03_conflict01 | T3 | Back row, **fleets only** |
| tw_jakku01_phase03_conflict02 | M1 | Middle row |
| tw_jakku01_phase03_conflict03 | B3 | Front row |
| tw_jakku01_phase04_conflict01 | T4 | Back row, **fleets only** |
| tw_jakku01_phase04_conflict02 | M2 | Middle row |
| tw_jakku01_phase04_conflict03 | B4 | Front row |

### Banner Scoring

**Offense Victory Bonuses:**
- Base Attack Success: +5 Banners
- First Attempt Victory: +10 Banners (total: 15)
- Second Attempt Victory: +5 Banners (total: 10)
- Survivor Bonus: +1 per surviving unit (max +5)
- Slot Bonus: +1 per empty slot if <5 units (max +4)
- **Maximum possible**: 64 Banners per attack

**Efficiency Tiers:**
- High (60+): Clean first attempt, survivors
- Medium (40-59): First attempt with losses, or second attempt
- Low (<40): Multiple attempts or heavy losses

**Defense Bonuses:**
- Set Squad: +30 Banners
- Set Fleet: +34 Banners

**Territory Conquest:**
- Front/Middle territory cleared: +450 Banners
- Back territory cleared: +900 Banners (doubled)
- Per defense slot: +10 Banners

### Attack Rules
- Each unit can only be used once (defense OR offense)
- Failed attacks still lock characters
- Defensive squads have persistent health/turn meter
- Must clear front row before middle, middle before back

---

## File Structure

```
swgoh/
├── swgoh_api_client.py      # Main CLI with all endpoints
├── swgoh_menu.py            # Interactive menu system
├── swgoh_web.py             # Flask web application
├── swgoh_ai_analyzer.py     # LangChain AI integration
├── swgoh_data_context.py    # Data loading and summarization
├── swgoh_prompts.py         # AI prompt templates
├── templates/               # Web UI HTML templates
├── data/                    # Cached data (gitignored)
├── requirements.txt         # Python dependencies
├── .env                     # Credentials (gitignored)
├── .env.example             # Credential template
├── swgoh                    # Main launcher script
├── run_web.sh               # Web server launcher
├── README.md                # This documentation
└── CHANGELOG.md             # Version history
```

---

## Troubleshooting

### "No TW logs found"
Run menu option 1 or `--endpoint twlogs` to fetch data first.

### "API credentials not found"
Check `.env` file has `SWGOH_API_KEY` and `SWGOH_DISCORD_ID`.

### AI features not working
1. Ensure correct API key is set for your provider
2. Check `DEFAULT_AI_PROVIDER` matches your configured provider
3. Verify `swgoh_ai_analyzer.py` is present

### Reports showing incorrect banner totals
Refresh TW data to fetch leaderboard data. Banner totals come from the authoritative leaderboard API.

### Port already in use (web UI)
```bash
lsof -i :5000
export FLASK_PORT=8080
python swgoh_web.py
```

### Styling looks broken (web UI)
Web UI uses Tailwind CSS from CDN. Check internet connection and refresh with Ctrl+F5.

---

## Development Notes

### Guild Information
- **Our Guild**: DarthJedii56
- **Guild ID**: `BQ4f8IJyRma4IWSSCurp4Q`
- **Default Ally Code**: `657146191`
- **Test Player**: devNull (in our guild)

### Tracking Defeats/Losses
Defeats are counted by finding players as defenders in opponent SQUAD_WIN events:
```python
# When our players appear as DEFENDERS in opponent attacks
our_defeats = opponent_df.groupby(['defender_id', 'defender_name']).size()
```

### Display Formats
- Attacks column: "X/Y" when losses exist (X wins, Y total), just "X" when no losses

### Common Pitfalls
1. `info.authorName` is the ATTACKER in SQUAD_WIN (not defender)
2. `zoneData.guildId` is the ATTACKING guild (not defending)
3. Output files from `--output` include header text before JSON
4. Only SQUAD_WIN events are in logs; losses must be inferred

---

## API Notes

The API requires a Patreon subscription ($1/month) and setup through the Mhanndalorian Discord bot.

- Simple API key authentication: suitable for single-user
- HMAC authentication: required for multi-user applications
- All requests are POST to `https://mhanndalorianbot.work/api`

---

## Future Improvements

- Extract opponent guild name from data
- Zone-by-zone analysis
- Timeline analysis of attacks
- Support for /gac and /tb endpoints
- Data visualization
