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
    country = policy.get("residence_country")
    countries = job.get("remote_countries")
    if country and isinstance(countries, list) and countries:
        if country.casefold() not in [c.casefold() for c in countries if isinstance(c, str)]:
            if job.get("relocation_supported") is True:
                review.append("verify relocation and destination work authorization")
            else:
                rejected.append("remote country restriction")
    if job.get("requires_local_residence") is True and country:
        destination = job.get("required_residence_country")
        if isinstance(destination, str) and destination.casefold() != country.casefold():
            rejected.append("existing local residence required")
        elif not destination:
            review.append("unknown required residence country")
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
