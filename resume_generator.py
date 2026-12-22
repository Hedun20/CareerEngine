"""Render an evidence-only resume from a private candidate profile."""
import json
import sys

def render(profile, focus=()):
    lines = [profile["name"], profile["headline"], profile.get("location","")]
    lines.extend(str(v) for v in profile.get("contact",{}).values() if v)
    lines += ["", "TECHNICAL SKILLS", ", ".join(profile.get("skills",[])), "", "PROFESSIONAL EXPERIENCE"]
    for entry in profile.get("experience",[]):
        lines += ["", entry["role"]+" | "+entry["company"], entry["start"]+" – "+(entry.get("end") or "Present")]
        achievements = [a for a in entry.get("achievements",[]) if a.get("verified") is True]
        achievements.sort(key=lambda a: -len(set(a.get("tags",[])) & set(focus)))
        lines.extend("- "+a["text"] for a in achievements)
    for heading,key in [("PROJECTS","projects"),("EDUCATION","education"),("LANGUAGES","languages")]:
        values = profile.get(key,[])
        if values:
            lines += ["",heading]
            lines.extend("- "+v["text"] for v in values if v.get("verified") is True)
    return "\n".join(lines)+"\n"

if __name__ == "__main__":
    with open(sys.argv[1],encoding="utf-8") as f:
        print(render(json.load(f),sys.argv[2:]),end="")
