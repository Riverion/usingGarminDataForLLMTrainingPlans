# Using Garmin Data for LLM Training Plans

Fetch your personal Garmin Connect data (activities + daily health stats) into a
local JSON file so any program or LLM can read it without re-authenticating.

## Quick start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set credentials

**PowerShell**
```powershell
$env:GARMIN_EMAIL    = "you@example.com"
$env:GARMIN_PASSWORD = "your-password"
```

**bash / zsh**
```bash
export GARMIN_EMAIL="you@example.com"
export GARMIN_PASSWORD="your-password"
```

> Credentials are read from environment variables and are never written to disk.

### 3. Run

```bash
python fetch_garmin_data.py
```

This writes `garmin_data.json` in the current directory.

## Output schema

```json
{
  "metadata": {
    "generated_on_date": "2026-06-14",
    "activity_count_requested": 30,
    "days_of_daily_stats_requested": 7
  },
  "athlete_profile": { ... },
  "recent_activities": [ ... ],
  "daily_health_stats": [ ... ]
}
```

Each `recent_activities` entry includes activity type, start time, distance,
duration, average/max heart rate, calories, and more.

Each `daily_health_stats` entry covers one day and includes steps, heart rate,
sleep score, stress level, body battery, and resting heart rate.

## Configuration via environment variables

| Variable | Default | Description |
|---|---|---|
| `GARMIN_EMAIL` | *(required)* | Garmin Connect e-mail |
| `GARMIN_PASSWORD` | *(required)* | Garmin Connect password |
| `GARMIN_ACTIVITY_COUNT` | `30` | Number of recent activities to fetch |
| `GARMIN_DAYS_OF_STATS` | `7` | Days of daily health stats to fetch |
| `GARMIN_OUTPUT_FILE` | `garmin_data.json` | Output file path |

## Notes

- `garmin_data.json` is in `.gitignore` — it contains personal health data and
  should not be committed.
- The `garminconnect` library caches auth tokens in `.garminconnect/` so
  subsequent runs don't re-trigger a full login.
- If Garmin requires MFA on first login, the library will prompt you
  interactively in the terminal.
