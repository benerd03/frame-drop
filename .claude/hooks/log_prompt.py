"""UserPromptSubmit 훅: 내가 Claude Code에 보낸 프롬프트를 전부 logs/prompts.jsonl에 자동 기록한다.

어떤 오류가 나도 작업을 막지 않도록 항상 exit 0으로 끝난다.
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return

    project_dir = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    log_dir = os.path.join(project_dir, "logs")
    os.makedirs(log_dir, exist_ok=True)

    record = {
        "ts": datetime.now(KST).isoformat(timespec="seconds"),
        "session_id": data.get("session_id"),
        "prompt": data.get("prompt", ""),
        "transcript_path": data.get("transcript_path"),
    }
    with open(os.path.join(log_dir, "prompts.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
