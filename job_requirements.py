"""Conservative technology extraction; mentions are not mandatory requirements."""
import re
from html.parser import HTMLParser

class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)

SKILLS = ("React", "TypeScript", "JavaScript", "Node.js", "Express", "MongoDB",
          "PostgreSQL", "SQL", "Oracle", "Docker", "Linux", "AWS", "Azure",
          "Python", "Next.js", "NestJS", "Redux", "MobX", "Playwright",
          "Vitest", "GitHub Actions", "Kubernetes", "RAG", "OCR", "LLM",
          "GraphQL", "REST", "Go", "Java", "Rust")

def extract(description):
    parser = PlainText()
    parser.feed(description or "")
    text = " ".join(parser.parts)
    return [skill for skill in SKILLS
            if re.search(r"(?<![\w.])" + re.escape(skill) + r"(?![\w.])", text, re.I)
            and (skill != "Go" or re.search(r"\b(?:Golang|Go programming|Go language)\b", text, re.I))]
