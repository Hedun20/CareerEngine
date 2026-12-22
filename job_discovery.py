"""Fetch public job listings from explicitly configured Greenhouse and Lever boards."""
import json
import sys
from job_requirements import extract
from urllib.request import urlopen, Request
from urllib.parse import quote, urlsplit

def fetch(url):
    with urlopen(Request(url, headers={"User-Agent":"CareerEngine/0.1"}), timeout=20) as response:
        return json.load(response)

def normalize(provider, employer, payload):
    rows = payload["jobs"] if provider == "greenhouse" else payload
    result = []
    for row in rows:
        url = row.get("absolute_url") if provider == "greenhouse" else row.get("hostedUrl")
        title = row.get("title") if provider == "greenhouse" else row.get("text")
        location = (row.get("location") or {}).get("name") if provider == "greenhouse" else (row.get("categories") or {}).get("location")
        if not url or not title or row.get("id") is None:
            continue
        description = row.get('content') if provider == 'greenhouse' else ' '.join([row.get('descriptionPlain') or row.get('description') or '', *[item.get('content', '') for item in row.get('lists', [])]])
        result.append(dict(description=description, mentioned_skills=extract(description), id=f"{provider}:{employer}:{row['id']}", employer=employer, role=title, jobUrl=url, location=location, source=provider, kind=None, compensation_eur=None, duration_months=None))
    return result

def discover(boards):
    jobs, errors, seen = [], [], set()
    for board in boards:
        provider, employer = board["provider"], board["employer"]
        token = quote(board["token"], safe="")
        try:
            if provider == "greenhouse":
                url = f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true"
            elif provider == "lever":
                url = f"https://api.lever.co/v0/postings/{token}?mode=json"
            else:
                raise ValueError("Unsupported provider")
            for job in normalize(provider, employer, fetch(url)):
                u = urlsplit(job["jobUrl"])
                key = (u.netloc.lower(), u.path.rstrip("/"))
                if key not in seen:
                    seen.add(key)
                    jobs.append(job)
        except Exception as exc:
            errors.append({"provider":provider,"employer":employer,"error":str(exc)})
    return {"jobs":jobs,"errors":errors}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(discover(json.load(f)), indent=2))
