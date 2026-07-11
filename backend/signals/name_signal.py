from rapidfuzz import fuzz

MAX_SCORE = 20

def score_name(participant, candidate):

    similarity = fuzz.ratio(
        participant["display_name"],
        candidate["name"]
    )

    score = (similarity / 100) * MAX_SCORE

    return {
        "signal": "Name Match",
        "score": round(score,2),
        "max_score": MAX_SCORE,
        "reason": f"Similarity = {similarity}%"
    }