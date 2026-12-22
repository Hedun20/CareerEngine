"""Dependency-free eligibility screening for normalized job records."""
import json
import sys

def screen(job, policy):
    rejected, review = [], []
    kind = job.get("kind")
    if kind not in ("employment", "contract"):
        review.append("unknown contract type")
    else:
        rules = policy[kind]
        for field in ("duration_months", "compensation_eur"):
            value = job.get(field)
            if field == "duration_months" and job.get("permanent") is True and kind == "employment":
                continue
            if value is None:
                review.append("unknown " + field)
            elif not isinstance(value, (int, float)) or isinstance(value, bool):
                review.append("invalid " + field)
            elif value < rules[field]:
                rejected.append("below minimum " + field)
        expected = "annual_gross" if kind == "employment" else "hourly"
        if job.get("compensation_basis") != expected:
            rejected = [r for r in rejected if r != "below minimum compensation_eur"]
            review.append("unverified compensation basis")
    for field in ("eligible_location", "work_authorization", "language_compatible", "work_mode_compatible"):
        if job.get(field) is False:
            rejected.append(field)
        elif job.get(field) is not True:
            review.append("unverified " + field)
    return {"status": "reject" if rejected else "review" if review else "eligible",
            "reasons": rejected, "unknowns": review}

def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python career_engine.py JOBS.json POLICY.json")
    with open(sys.argv[1], encoding="utf-8") as f:
        jobs = json.load(f)
    with open(sys.argv[2], encoding="utf-8") as f:
        policy = json.load(f)
    print(json.dumps([{"id": j["id"], **screen(j, policy)} for j in jobs], indent=2))

if __name__ == "__main__":
    main()
