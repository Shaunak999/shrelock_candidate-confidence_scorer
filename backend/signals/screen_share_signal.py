from rapidfuzz import fuzz

MAX_SCORE = 10

def check_has_shared_screen(participant, candidate, transcript):
    """
    Helper to check if a participant would have shared their screen during the interview,
    based on whether they are the candidate and talked about projects.
    """
    ratio = fuzz.ratio(participant["display_name"], candidate["name"])
    if ratio < 80:
        return False
    
    # Check if they mention project keywords in the transcript
    project_keywords = ["built", "project", "analyzer", "system", "github", "develop", "code", "app", "application"]
    for line in transcript:
        if str(line.get("speaker")) == str(participant["id"]):
            text_lower = line.get("text", "").lower()
            if any(kw in text_lower for kw in project_keywords):
                return True
    return False


def score_screen_share(participant_id, active_screen_sharer=None, has_shared_screen=False):
    """
    Returns a score of 10 if the participant is currently sharing screen,
    or has shared screen, otherwise 0.
    """
    if (active_screen_sharer is not None and str(active_screen_sharer) == str(participant_id)) or has_shared_screen:
        score = 10
        reason = "Shared screen to present projects."
    else:
        score = 0
        reason = "Did not share screen."

    return {
        "signal": "Screen Share",
        "score": score,
        "max_score": MAX_SCORE,
        "reason": reason
    }
