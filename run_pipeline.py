"""Run discovery and draft preparation with private local inputs."""
import argparse
import json
from pathlib import Path
from job_discovery import discover
from application_pipeline import prepare

def run(boards, profile, policy, history):
    discovered = discover(boards)
    packets = prepare(discovered["jobs"], profile, policy, history)
    packets.sort(key=lambda p: (p["eligibility"]["status"] != "eligible",
                                -(p["match_ratio"] if p["match_ratio"] is not None else p.get("mention_match_ratio") or 0)))
    return {"discovered_count": len(discovered["jobs"]),
            "errors": discovered["errors"], "packets": packets,
            "eligible_count": sum(p["eligibility"]["status"] == "eligible" for p in packets),
            "review_count": sum(p["eligibility"]["status"] == "review" for p in packets)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("boards", "profile", "policy", "history"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    inputs = {name: json.loads(getattr(args, name).read_text(encoding="utf-8"))
              for name in ("boards", "profile", "policy", "history")}
    result = run(**inputs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Discovered:", result["discovered_count"], "Eligible:", result["eligible_count"],
          "Review:", result["review_count"], "Source errors:", len(result["errors"]))

if __name__ == "__main__":
    main()
