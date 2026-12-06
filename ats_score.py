# ats_score.py

def compute_ats_score(resume_skills, job_skills):
    """
    resume_skills: list of strings (detected)
    job_skills: list of strings (job desc skills)
    returns: (score:int, missing:list, matched:list)
    """
    resume = [s.lower().strip() for s in resume_skills]
    job = [s.lower().strip() for s in job_skills if s.strip()]

    if len(job) == 0:
        return 0, job, []

    matched = [j for j in job if j in resume]
    missing = [j for j in job if j not in resume]

    score = int(round((len(matched) / len(job)) * 100))
    return score, missing, matched
