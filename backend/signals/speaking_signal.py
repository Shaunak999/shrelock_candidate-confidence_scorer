MAX_SCORE = 15

def score_speaking(participant, all_participants, transcript=None):
    """
    Score based on speaking duration relative to others.
    If transcript is provided, calculate speaking duration from it.
    Otherwise, assume speaking_duration is in participant data.
    """
    
    # Calculate speaking duration from transcript if provided
    if transcript:
        participant_id = participant["id"]
        speaking_count = sum(1 for item in transcript if str(item.get("speaker")) == str(participant_id))
        participant_speaking = speaking_count
        
        # Calculate speaking counts for all participants
        all_speaking = {}
        for p in all_participants:
            p_id = p["id"]
            all_speaking[p_id] = sum(1 for item in transcript if str(item.get("speaker")) == str(p_id))
        
        longest = max(all_speaking.values()) if all_speaking else 1
        ratio = participant_speaking / longest if longest > 0 else 0
    else:
        # Fallback to expecting speaking_duration in participant data
        longest = max(
            p.get("speaking_duration", 0)
            for p in all_participants
        )
        
        ratio = participant.get("speaking_duration", 0) / longest if longest > 0 else 0

    score = ratio * MAX_SCORE

    return {

        "signal":"Speaking",

        "score":round(score,2),

        "max_score":MAX_SCORE,

        "reason":"Speaking duration compared to others."
    }