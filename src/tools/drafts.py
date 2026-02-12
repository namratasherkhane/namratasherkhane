from pathlib import Path
from datetime import datetime


def save_draft(drafts_dir: Path, platform: str, content: str) -> Path:
    drafts_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    safe_platform = platform.lower().replace(" ", "-")
    filename = f"{timestamp}-{safe_platform}.md"
    path = drafts_dir / filename
    path.write_text(content, encoding="utf-8")
    return path
