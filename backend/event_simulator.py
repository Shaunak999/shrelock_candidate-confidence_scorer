import json
from datetime import datetime
from rapidfuzz import fuzz
from signals.name_signal import score_name
from signals.email_signal import score_email
from signals.join_time_signal import score_join_time
from signals.speaking_signal import score_speaking
from signals.resume_signal import score_resume_progressive, get_full_resume_analysis
from signals.screen_share_signal import score_screen_share


def parse_time_to_seconds(time_str):
    """
    Converts MM:SS to seconds (e.g. "02:30" -> 150)
    """
    try:
        parts = time_str.split(":")
        if len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
        elif len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    except Exception:
        pass
    return 0


def format_seconds_to_time(seconds):
    """
    Converts seconds to MM:SS
    """
    mins = seconds // 60
    secs = seconds % 60
    return f"{mins:02d}:{secs:02d}"


def get_join_time_seconds(join_time_str, scheduled_time_str):
    """
    Calculates elapsed seconds of join time relative to scheduled time (10:00).
    For example: scheduled 10:00, joined 10:01 -> +60 seconds.
    joined 09:58 -> -120 seconds.
    """
    try:
        # Get HH:MM parts
        if "T" in scheduled_time_str:
            sched_part = scheduled_time_str.split("T")[1]
            sched_time = ":".join(sched_part.split(":")[:2])  # "10:00"
        else:
            sched_time = scheduled_time_str

        sched_dt = datetime.strptime(sched_time, "%H:%M")
        join_dt = datetime.strptime(join_time_str, "%H:%M")

        diff_seconds = (join_dt - sched_dt).total_seconds()
        return int(diff_seconds)
    except Exception:
        return 0


def generate_timeline(participants, candidate, meeting, transcript):
    """
    Generates a list of chronological events from the raw mock data, 
    calculates scores dynamically at each event, and returns the list.
    """
    scheduled_time = meeting.get("scheduled_time", "10:00")
    
    # 1. Identify which participant is the candidate (for screen share and resume matching)
    candidate_name = candidate.get("name", "")
    candidate_id = None
    best_match_ratio = 0
    for p in participants:
        ratio = fuzz.ratio(p["display_name"], candidate_name)
        if ratio > best_match_ratio:
            best_match_ratio = ratio
            candidate_id = p["id"]

    # 2. Build initial list of raw events (Joins and Transcripts)
    raw_events = []

    # Map participant first speaking times to adjust join times if necessary
    first_speak_times = {}
    for line in transcript:
        speaker = line.get("speaker")
        line_seconds = parse_time_to_seconds(line.get("time", "00:00"))
        if speaker not in first_speak_times:
            first_speak_times[speaker] = line_seconds

    # A. Participant Joined Events
    for p in participants:
        join_seconds = get_join_time_seconds(p["join_time"], scheduled_time)
        
        # Prevent paradox where a participant speaks before joining in simulation
        if p["id"] in first_speak_times:
            join_seconds = min(join_seconds, first_speak_times[p["id"]] - 5)

        raw_events.append({
            "seconds": join_seconds,
            "type": "PARTICIPANT_JOINED",
            "participant_id": p["id"],
            "display_name": p["display_name"],
            "data": p
        })

    # B. Transcript Arrived Events
    for line_idx, line in enumerate(transcript):
        line_seconds = parse_time_to_seconds(line.get("time", "00:00"))
        speaker_id = line.get("speaker")
        speaker_name = next((p["display_name"] for p in participants if p["id"] == speaker_id), "Unknown")
        
        raw_events.append({
            "seconds": line_seconds,
            "type": "TRANSCRIPT_ARRIVED",
            "participant_id": speaker_id,
            "display_name": speaker_name,
            "data": {
                "index": line_idx,
                "text": line.get("text", "")
            }
        })

    # C. Screen Share Events (Injected dynamically when candidate talks about projects)
    # Check if candidate mentions project keywords
    project_keywords = ["built", "project", "analyzer", "system", "github", "develop", "code", "app", "application"]
    candidate_project_line_seconds = None
    
    for line in transcript:
        if str(line.get("speaker")) == str(candidate_id):
            text_lower = line.get("text", "").lower()
            if any(kw in text_lower for kw in project_keywords):
                candidate_project_line_seconds = parse_time_to_seconds(line.get("time", "00:00"))
                break

    if candidate_project_line_seconds is not None and candidate_id is not None:
        # Start screen share 5 seconds after they mention projects
        start_seconds = candidate_project_line_seconds + 5
        # Stop screen share 90 seconds later (or at the end of the meeting)
        end_seconds = start_seconds + 90
        
        candidate_name = next((p["display_name"] for p in participants if p["id"] == candidate_id), "Candidate")
        
        raw_events.append({
            "seconds": start_seconds,
            "type": "SCREEN_SHARE_STARTED",
            "participant_id": candidate_id,
            "display_name": candidate_name,
            "data": {}
        })
        
        raw_events.append({
            "seconds": end_seconds,
            "type": "SCREEN_SHARE_ENDED",
            "participant_id": candidate_id,
            "display_name": candidate_name,
            "data": {}
        })

    # Sort raw events chronologically
    # If seconds are equal, sort JOIN first, then TRANSCRIPT, then SCREEN_SHARE
    type_priority = {
        "PARTICIPANT_JOINED": 0,
        "TRANSCRIPT_ARRIVED": 1,
        "SCREEN_SHARE_STARTED": 2,
        "SCREEN_SHARE_ENDED": 3
    }
    raw_events.sort(key=lambda x: (x["seconds"], type_priority[x["type"]]))

    # 3. Simulate the timeline event-by-event and calculate progressive scores
    timeline_ticks = []
    
    # State tracking
    active_participants = []
    active_transcript = []
    active_screen_sharer = None
    participants_who_shared = set()
    
    # Pre-cache the full resume analysis for all participants once to make progressive scoring instant
    full_resume_analyses = {}
    for p in participants:
        full_resume_analyses[p["id"]] = get_full_resume_analysis(p, candidate, transcript)

    for idx, event in enumerate(raw_events):
        # Update active states
        if event["type"] == "PARTICIPANT_JOINED":
            # Add to active participant if not already there
            p_data = event["data"]
            if p_data["id"] not in [p["id"] for p in active_participants]:
                active_participants.append(p_data)
        
        elif event["type"] == "TRANSCRIPT_ARRIVED":
            # Reconstruct the transcript line
            active_transcript.append({
                "time": format_seconds_to_time(max(0, event["seconds"])),
                "speaker": event["participant_id"],
                "text": event["data"]["text"]
            })
            
        elif event["type"] == "SCREEN_SHARE_STARTED":
            active_screen_sharer = event["participant_id"]
            participants_who_shared.add(event["participant_id"])
            
        elif event["type"] == "SCREEN_SHARE_ENDED":
            if active_screen_sharer == event["participant_id"]:
                active_screen_sharer = None

        # Build descriptive description of the event
        desc = ""
        if event["type"] == "PARTICIPANT_JOINED":
            join_minutes = event["seconds"] / 60
            if join_minutes < 0:
                desc = f"{event['display_name']} joined the meeting ({abs(join_minutes):.1f}m early)"
            else:
                desc = f"{event['display_name']} joined the meeting ({join_minutes:.1f}m late)"
        elif event["type"] == "TRANSCRIPT_ARRIVED":
            desc = f"{event['display_name']} said: \"{event['data']['text']}\""
        elif event["type"] == "SCREEN_SHARE_STARTED":
            desc = f"{event['display_name']} started sharing screen"
        elif event["type"] == "SCREEN_SHARE_ENDED":
            desc = f"{event['display_name']} stopped sharing screen"

        # Calculate scores for all active participants at this tick
        tick_scores = []
        for p in active_participants:
            # 1. Name Match
            name_res = score_name(p, candidate)
            
            # 2. Email Match
            email_res = score_email(p, candidate)
            
            # 3. Join Time
            join_res = score_join_time(p, meeting)
            
            # 4. Speaking Score (relative to all participants joined so far)
            speak_res = score_speaking(p, active_participants, active_transcript)
            
            # 5. Progressive Resume Match
            p_full_analysis = full_resume_analyses.get(p["id"], {})
            resume_res = score_resume_progressive(p, candidate, transcript, active_transcript)
            
            # 6. Screen Share Match
            screen_res = score_screen_share(
                p["id"],
                active_screen_sharer,
                has_shared_screen=p["id"] in participants_who_shared
            )

            # Accumulate scores
            signal_results = [name_res, email_res, join_res, speak_res, resume_res, screen_res]
            total_score = sum(s["score"] for s in signal_results)
            max_score = sum(s["max_score"] for s in signal_results)
            
            confidence = 0
            if max_score > 0:
                confidence = round((total_score / max_score) * 100, 2)

            tick_scores.append({
                "participant_id": p["id"],
                "display_name": p["display_name"],
                "confidence": confidence,
                "total_score": round(total_score, 2),
                "max_score": max_score,
                "signals": signal_results
            })

        # Rank participants (highest confidence first)
        tick_scores.sort(key=lambda x: x["confidence"], reverse=True)
        
        top_candidate = tick_scores[0] if tick_scores else None
        ambiguous = False
        if len(tick_scores) > 1:
            diff = tick_scores[0]["confidence"] - tick_scores[1]["confidence"]
            if diff < 5:
                ambiguous = True

        timeline_ticks.append({
            "tick_index": idx,
            "seconds": event["seconds"],
            "timestamp": format_seconds_to_time(max(0, event["seconds"])),
            "event_type": event["type"],
            "participant_id": event["participant_id"],
            "display_name": event["display_name"],
            "description": desc,
            "active_screen_sharer": active_screen_sharer,
            "results": {
                "candidate": top_candidate,
                "ranking": tick_scores,
                "ambiguous": ambiguous
            }
        })

    return timeline_ticks
