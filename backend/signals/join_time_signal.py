from datetime import datetime

MAX_SCORE = 5

def score_join_time(participant, meeting):

    # Extract HH:MM from scheduled_time (format: "2026-07-10T10:00:00")
    scheduled_time = meeting.get("scheduled_time", "")
    if "T" in scheduled_time:
        time_part = scheduled_time.split("T")[1]  # Get "10:00:00"
        time_str = ":".join(time_part.split(":")[:2])  # Get "10:00"
    else:
        time_str = scheduled_time

    start = datetime.strptime(time_str, "%H:%M")

    joined = datetime.strptime(participant["join_time"], "%H:%M")

    # Calculate time difference in minutes (handle both early and late arrivals)
    total_seconds = (joined - start).total_seconds()
    diff_minutes = total_seconds / 60
    
    # Early arrivals are good (negative diff), normalize to absolute
    # But penalize being too early (more than 10 minutes)
    if diff_minutes < -10:
        score = 0
        reason = f"Joined {abs(diff_minutes):.0f} minutes early (too early)"
    elif diff_minutes < 0:
        score = 5  # Early is good
        reason = f"Joined {abs(diff_minutes):.0f} minutes early"
    elif diff_minutes <= 2:
        score = 5
        reason = f"Joined {diff_minutes:.0f} minutes late"
    elif diff_minutes <= 5:
        score = 4
        reason = f"Joined {diff_minutes:.0f} minutes late"
    elif diff_minutes <= 10:
        score = 2
        reason = f"Joined {diff_minutes:.0f} minutes late"
    else:
        score = 0
        reason = f"Joined {diff_minutes:.0f} minutes late"

    return {
        "signal":"Join Time",
        "score":score,
        "max_score":MAX_SCORE,
        "reason":reason
    }