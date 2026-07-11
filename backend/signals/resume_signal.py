import os
import json
import hashlib
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

MAX_SCORE = 20
CACHE_DIR = "cache"
CACHE_FILE = os.path.join(CACHE_DIR, "resume_cache.json")


def load_cache():
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except Exception:
            return {}
    return {}


def save_cache(cache):
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as file:
            json.dump(cache, file, indent=2)
    except Exception:
        pass


def get_participant_transcript(participant_id, transcript):
    participant_lines = []
    for line in transcript:
        if str(line["speaker"]) == str(participant_id):
            participant_lines.append(line["text"])
    return "\n".join(participant_lines)


def ask_gemini(resume, participant_text):
    prompt = f"""
You are comparing a candidate's resume with what ONE participant said during an interview.

Resume:
{json.dumps(resume, indent=2)}

Transcript:
{participant_text}

Your job:

1. Find matching skills.
2. Find matching projects.
3. Find matching education.
4. Find matching work experience.
5. Give an overall similarity score from 0-100.

Return ONLY valid JSON.

Example:

{{
    "score": 84,
    "matched_skills": [
        "Python",
        "React"
    ],
    "matched_projects": [
        "Resume Analyzer"
    ],
    "matched_education": true,
    "matched_experience": false
}}
"""

    message = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        model="llama-3.3-70b-versatile",
    )

    return message.choices[0].message.content


def clean_json(text):
    text = text.replace("```json", "")
    text = text.replace("```", "")
    text = text.strip()
    return json.loads(text)


def build_reason(result):
    reasons = []
    if result.get("matched_skills"):
        reasons.append(
            f"Matched skills: {', '.join(result['matched_skills'])}"
        )
    if result.get("matched_projects"):
        reasons.append(
            f"Matched projects: {', '.join(result['matched_projects'])}"
        )
    if result.get("matched_education"):
        reasons.append("Education matched")
    if result.get("matched_experience"):
        reasons.append("Experience matched")

    if len(reasons) == 0:
        reasons.append("Very little resume overlap")

    return " | ".join(reasons)


def get_full_resume_analysis(participant, candidate, transcript):
    """
    Retrieves or calculates the full resume matching analysis for a participant
    using the full transcript. Caches results to avoid API calls.
    """
    participant_text = get_participant_transcript(
        participant["id"],
        transcript
    )

    if participant_text.strip() == "":
        return {
            "score": 0,
            "matched_skills": [],
            "matched_projects": [],
            "matched_education": False,
            "matched_experience": False
        }

    # MD5 hash of participant text + candidate email for cache key
    hasher = hashlib.md5()
    hasher.update(f"{candidate.get('email', '')}_{participant_text}".encode("utf-8"))
    cache_key = hasher.hexdigest()

    cache = load_cache()
    if cache_key in cache:
        return cache[cache_key]

    try:
        gemini_response = ask_gemini(
            candidate,
            participant_text
        )
        result = clean_json(gemini_response)
        
        # Save to cache
        cache[cache_key] = result
        save_cache(cache)
        return result
    except Exception as e:
        # Return empty result so we don't crash
        return {
            "score": 0,
            "matched_skills": [],
            "matched_projects": [],
            "matched_education": False,
            "matched_experience": False,
            "error": str(e)
        }


def score_resume(
    participant,
    candidate,
    transcript
):
    """
    Computes final resume score for compatibility with single-shot identifier.
    Uses cached analysis of full transcript.
    """
    result = get_full_resume_analysis(participant, candidate, transcript)
    
    if result.get("error"):
        return {
            "signal": "Resume Match",
            "score": 0,
            "max_score": MAX_SCORE,
            "reason": f"Gemini Error: {result['error']}"
        }

    similarity = result.get("score", 0)
    score = round((similarity / 100) * MAX_SCORE, 2)

    return {
        "signal": "Resume Match",
        "score": score,
        "max_score": MAX_SCORE,
        "reason": build_reason(result)
    }


def score_resume_progressive(
    participant,
    candidate,
    full_transcript,
    current_transcript
):
    """
    Scores the resume signal progressively based on how much of the matched
    information has been spoken up to the current timestamp.
    """
    # 1. Get the final analysis of the full interview transcript for this participant
    full_analysis = get_full_resume_analysis(participant, candidate, full_transcript)
    
    # 2. Get participant text in current_transcript
    current_participant_text = get_participant_transcript(
        participant["id"],
        current_transcript
    )

    if current_participant_text.strip() == "":
        return {
            "signal": "Resume Match",
            "score": 0,
            "max_score": MAX_SCORE,
            "reason": "Participant did not speak."
        }

    if full_analysis.get("error"):
        return {
            "signal": "Resume Match",
            "score": 0,
            "max_score": MAX_SCORE,
            "reason": f"Gemini Error: {full_analysis['error']}"
        }

    # 3. Match spoken keywords in current participant transcript against the full analysis
    matched_skills = full_analysis.get("matched_skills", [])
    matched_projects = full_analysis.get("matched_projects", [])
    matched_education = full_analysis.get("matched_education", False)
    matched_experience = full_analysis.get("matched_experience", False)

    text_lower = current_participant_text.lower()

    mentioned_skills = [s for s in matched_skills if s.lower() in text_lower]
    mentioned_projects = [p for p in matched_projects if p.lower() in text_lower]

    college = candidate.get("college", "")
    college_mentioned = college.lower() in text_lower if college else False
    education_matched = matched_education and college_mentioned

    experience_keywords = ["work", "experience", "intern", "job", "company", "role"]
    experience_mentioned = any(kw in text_lower for kw in experience_keywords)
    experience_matched = matched_experience and experience_mentioned

    # 4. Calculate score based on ratio of matched items spoken so far
    total_items = len(matched_skills) + len(matched_projects) + (1 if matched_education else 0) + (1 if matched_experience else 0)

    if total_items == 0:
        score = 0
        reason = "Very little resume overlap"
    else:
        actual_items = len(mentioned_skills) + len(mentioned_projects) + (1 if education_matched else 0) + (1 if experience_matched else 0)
        ratio = actual_items / total_items
        
        final_similarity = full_analysis.get("score", 0)
        final_score = (final_similarity / 100) * MAX_SCORE
        score = round(final_score * ratio, 2)

        # Build progressive reason
        result_subset = {
            "matched_skills": mentioned_skills,
            "matched_projects": mentioned_projects,
            "matched_education": education_matched,
            "matched_experience": experience_matched
        }
        reason = build_reason(result_subset)

    return {
        "signal": "Resume Match",
        "score": score,
        "max_score": MAX_SCORE,
        "reason": reason
    }
