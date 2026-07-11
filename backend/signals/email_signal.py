MAX_SCORE = 20

def score_email(participant, candidate):

    if participant["email"] == candidate["email"]:

        score = 20
        reason = "Email matched."

    else:

        score = 0
        reason = "Email mismatch."

    return {

        "signal":"Email",

        "score":score,

        "max_score":MAX_SCORE,

        "reason":reason
    }