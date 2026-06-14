"""Fetch Garmin Connect activity and health data and write it to a local JSON file.

This script authenticates with Garmin Connect using credentials stored in
environment variables, downloads recent activities and daily health stats,
and writes the combined dataset to ``garmin_data.json`` so that any program
or LLM can consume it without re-authenticating.

Usage::

    python fetch_garmin_data.py

Required environment variables:
    GARMIN_EMAIL    – Garmin Connect account e-mail address
    GARMIN_PASSWORD – Garmin Connect account password

Optional environment variables:
    GARMIN_ACTIVITY_COUNT  – number of recent activities to fetch (default 30)
    GARMIN_DAYS_OF_STATS   – number of past days of daily stats to fetch (default 7)
    GARMIN_OUTPUT_FILE     – output file path (default garmin_data.json)
"""

import json
import os
import sys
from datetime import date, timedelta

import garminconnect


GARMIN_EMAIL = os.environ.get("GARMIN_EMAIL")
GARMIN_PASSWORD = os.environ.get("GARMIN_PASSWORD")
GARMIN_ACTIVITY_COUNT = int(os.environ.get("GARMIN_ACTIVITY_COUNT", "30"))
GARMIN_DAYS_OF_STATS = int(os.environ.get("GARMIN_DAYS_OF_STATS", "7"))
GARMIN_OUTPUT_FILE = os.environ.get("GARMIN_OUTPUT_FILE", "garmin_data.json")


def validate_required_environment_variables() -> None:
    """Raise a clear error if GARMIN_EMAIL or GARMIN_PASSWORD are missing.

    Checked early so the user gets an actionable message before any network
    calls are attempted.
    """
    missing = [name for name in ("GARMIN_EMAIL", "GARMIN_PASSWORD") if not os.environ.get(name)]
    if missing:
        raise EnvironmentError(
            f"Missing required environment variable(s): {', '.join(missing)}.\n"
            "Set them before running this script:\n"
            "  Windows PowerShell : $env:GARMIN_EMAIL='you@example.com'\n"
            "  bash/zsh           : export GARMIN_EMAIL='you@example.com'"
        )


def authenticate_with_garmin_connect(email: str, password: str) -> garminconnect.Garmin:
    """Authenticate with Garmin Connect and return an authenticated client.

    Uses the garminconnect library's built-in token caching so repeated runs
    don't trigger a full login every time.
    """
    client = garminconnect.Garmin(email, password)
    client.login()
    return client


def fetch_recent_activities(
    garmin_client: garminconnect.Garmin,
    activity_count: int,
) -> list[dict]:
    """Fetch the most recent activities from Garmin Connect.

    Returns a list of activity dicts as returned by the Garmin API, each
    containing fields like activityType, startTimeLocal, distance, duration,
    averageHR, maxHR, calories, and more.
    """
    return garmin_client.get_activities(0, activity_count)


def fetch_daily_health_stats_for_date_range(
    garmin_client: garminconnect.Garmin,
    number_of_days: int,
) -> list[dict]:
    """Fetch daily health statistics for the past *number_of_days* days.

    Each entry covers one calendar day and includes resting heart rate, stress,
    sleep score, body battery, steps, and other Garmin health metrics.
    Returns a list ordered from oldest to newest.
    """
    today = date.today()
    daily_stats = []

    for days_ago in range(number_of_days - 1, -1, -1):
        target_date = today - timedelta(days=days_ago)
        date_string = target_date.isoformat()

        day_stats: dict = {"date": date_string}

        try:
            day_stats["steps"] = garmin_client.get_steps_data(date_string)
        except Exception:
            day_stats["steps"] = None

        try:
            day_stats["heart_rate"] = garmin_client.get_heart_rates(date_string)
        except Exception:
            day_stats["heart_rate"] = None

        try:
            day_stats["sleep"] = garmin_client.get_sleep_data(date_string)
        except Exception:
            day_stats["sleep"] = None

        try:
            day_stats["stress"] = garmin_client.get_stress_data(date_string)
        except Exception:
            day_stats["stress"] = None

        try:
            day_stats["body_battery"] = garmin_client.get_body_battery(date_string)
        except Exception:
            day_stats["body_battery"] = None

        try:
            day_stats["resting_heart_rate"] = garmin_client.get_rhr_day(date_string)
        except Exception:
            day_stats["resting_heart_rate"] = None

        daily_stats.append(day_stats)

    return daily_stats


def fetch_athlete_user_profile(garmin_client: garminconnect.Garmin) -> dict:
    """Fetch the athlete's Garmin Connect user profile.

    Returns a dict with display name, full name, profile image URL, and
    account-level settings.
    """
    return garmin_client.get_user_profile()


def build_garmin_dataset(
    athlete_profile: dict,
    recent_activities: list[dict],
    daily_health_stats: list[dict],
) -> dict:
    """Assemble all fetched Garmin data into a single structured dictionary.

    The returned dict is the schema written to the output JSON file.  It is
    intentionally flat at the top level so downstream consumers can navigate
    it without prior knowledge of Garmin's internal API structure.
    """
    return {
        "metadata": {
            "generated_on_date": date.today().isoformat(),
            "activity_count_requested": GARMIN_ACTIVITY_COUNT,
            "days_of_daily_stats_requested": GARMIN_DAYS_OF_STATS,
        },
        "athlete_profile": athlete_profile,
        "recent_activities": recent_activities,
        "daily_health_stats": daily_health_stats,
    }


def write_dataset_to_json_file(dataset: dict, output_file_path: str) -> None:
    """Serialize *dataset* to a pretty-printed JSON file at *output_file_path*.

    Uses UTF-8 encoding and 2-space indentation so the file is human-readable
    and LLM-friendly without being excessively large.
    """
    with open(output_file_path, "w", encoding="utf-8") as file_handle:
        json.dump(dataset, file_handle, indent=2, ensure_ascii=False, default=str)


def main() -> None:
    """Orchestrate authentication, data fetching, and writing to disk."""
    validate_required_environment_variables()

    print("Authenticating with Garmin Connect…")
    garmin_client = authenticate_with_garmin_connect(GARMIN_EMAIL, GARMIN_PASSWORD)

    print(f"Fetching {GARMIN_ACTIVITY_COUNT} recent activities…")
    recent_activities = fetch_recent_activities(garmin_client, GARMIN_ACTIVITY_COUNT)

    print(f"Fetching {GARMIN_DAYS_OF_STATS} days of daily health stats…")
    daily_health_stats = fetch_daily_health_stats_for_date_range(garmin_client, GARMIN_DAYS_OF_STATS)

    print("Fetching athlete profile…")
    athlete_profile = fetch_athlete_user_profile(garmin_client)

    dataset = build_garmin_dataset(athlete_profile, recent_activities, daily_health_stats)

    print(f"Writing data to {GARMIN_OUTPUT_FILE}…")
    write_dataset_to_json_file(dataset, GARMIN_OUTPUT_FILE)

    activity_count = len(recent_activities)
    print(
        f"Done. {activity_count} activities and {GARMIN_DAYS_OF_STATS} days of "
        f"health stats written to {GARMIN_OUTPUT_FILE}."
    )


if __name__ == "__main__":
    try:
        main()
    except EnvironmentError as environment_error:
        print(f"Configuration error: {environment_error}", file=sys.stderr)
        sys.exit(1)
    except garminconnect.GarminConnectAuthenticationError as auth_error:
        print(f"Authentication failed: {auth_error}", file=sys.stderr)
        sys.exit(1)
    except garminconnect.GarminConnectConnectionError as connection_error:
        print(f"Connection error: {connection_error}", file=sys.stderr)
        sys.exit(1)
