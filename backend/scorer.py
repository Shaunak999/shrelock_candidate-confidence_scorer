from signals.name_signal import score_name
from signals.email_signal import score_email
from signals.join_time_signal import score_join_time
from signals.speaking_signal import score_speaking
from signals.resume_signal import score_resume
from signals.screen_share_signal import score_screen_share, check_has_shared_screen


def score_participant(
    participant,
    candidate,
    meeting,
    participants,
    transcript
):
    """
    Runs every signal for ONE participant.
    """

    signal_results = []

    signal_results.append(
        score_name(participant, candidate)
    )

    signal_results.append(
        score_email(participant, candidate)
    )

    signal_results.append(
        score_join_time(participant, meeting)
    )

    signal_results.append(
        score_speaking(participant, participants, transcript)
    )

    signal_results.append(
        score_resume(
            participant,
            candidate,
            transcript
        )
    )

    # Detect if they shared screen (static check)
    has_shared = check_has_shared_screen(participant, candidate, transcript)
    signal_results.append(
        score_screen_share(
            participant["id"],
            active_screen_sharer=None,
            has_shared_screen=has_shared
        )
    )

    total_score = sum(signal["score"] for signal in signal_results)
    max_score = sum(signal["max_score"] for signal in signal_results)

    confidence = 0

    if max_score > 0:
        confidence = round((total_score / max_score) * 100, 2)

    return {
        "participant_id": participant["id"],
        "display_name": participant["display_name"],
        "confidence": confidence,
        "total_score": round(total_score, 2),
        "max_score": max_score,
        "signals": signal_results
    }


def identify_candidate(
    participants,
    candidate,
    meeting,
    transcript
):
    """
    Scores every participant and ranks them.
    """

    results = []

    for participant in participants:

        result = score_participant(
            participant,
            candidate,
            meeting,
            participants,
            transcript
        )

        results.append(result)

    # Highest confidence first
    results.sort(
        key=lambda x: x["confidence"],
        reverse=True
    )

    top_candidate = results[0]

    ambiguous = False

    if len(results) > 1:
        difference = (
            results[0]["confidence"]
            - results[1]["confidence"]
        )

        if difference < 5:
            ambiguous = True

    return {
        "candidate": top_candidate,
        "ranking": results,
        "ambiguous": ambiguous
    }