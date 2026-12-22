"""Prepare review-only application packets from normalized jobs and private profiles."""
from career_engine import screen
from resume_generator import render
import json
import sys

def prepare(jobs, profile, policy, history):
    seen = {r["id"] for r in history}
    seen_urls = {r.get("jobUrl") for r in history if r.get("jobUrl")}
    packets = []
    for job in jobs:
        if job["id"] in seen or job.get("jobUrl") in seen_urls:
            continue
        seen.add(job["id"])
        if job.get("jobUrl"):
            seen_urls.add(job["jobUrl"])
        eligibility = screen(job, policy)
        if eligibility["status"] == "reject":
            continue
        required = {s.casefold(): s for s in job.get("required_skills", [])}
        skills = {s.casefold() for s in profile.get("skills", [])}
        matched = sorted(required[k] for k in required.keys() & skills)
        missing = sorted(required[k] for k in required.keys() - skills)
        mentioned = {s.casefold(): s for s in job.get("mentioned_skills", [])}
        matched_mentions = sorted(mentioned[k] for k in mentioned.keys() & skills)
        facts = [a["text"] for e in profile.get("experience", []) for a in e.get("achievements", []) if a.get("verified") is True]
        letter = f"Dear Hiring Team,\n\nI am interested in the {job['role']} position at {job['employer']}.\n"
        if matched:
            letter += "My listed skills include " + ", ".join(matched) + ".\n"
        if facts:
            letter += "\n" + facts[0] + "\n"
        letter += "\nI would welcome the opportunity to discuss how my experience could contribute to your team.\n\nKind regards,\n" + profile["name"] + "\n"
        packets.append({"id":job["id"],"jobUrl":job.get("jobUrl"),"eligibility":eligibility,"matched_skills":matched,"unconfirmed_skills":missing,"matched_mentions":matched_mentions,"mention_match_ratio":len(matched_mentions)/len(mentioned) if mentioned else None,"match_ratio":len(matched)/len(required) if required else None,"resume":render(profile,matched or matched_mentions),"cover_letter":letter,"status":"draft","requires_review":True})
    return packets

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        inputs=json.load(f)
    print(json.dumps(prepare(**inputs),ensure_ascii=False,indent=2))
