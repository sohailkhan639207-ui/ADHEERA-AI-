from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SKILLS = BASE / "skills"

ALLOWED = {
    "trader-news",
    "trader-analyst",
    "trader-screener",
    "trader-alerts",
    "trader-risk",
    "timesfm-forecasting",
}

def list_skills():
    result = []

    for name in sorted(ALLOWED):
        path = SKILLS / name / "SKILL.md"

        result.append({
            "name": name,
            "installed": path.is_file(),
            "loaded": False
        })

    return result

def load_skill(name):
    if name not in ALLOWED:
        raise ValueError("Unknown skill")

    path = SKILLS / name / "SKILL.md"

    if not path.is_file():
        raise FileNotFoundError(name)

    content = path.read_text(encoding="utf-8")

    return {
        "name": name,
        "content": content,
        "characters": len(content)
    }
