#!/usr/bin/env python3
"""UserPromptSubmit hook: block prompts that contain credentials or personal data.

stdin : Claude Code hook JSON (uses the "prompt" field)
stdout: block decision JSON when something is found
exit 0 always. A hook error must never lock the user out of Claude Code.
"""
import json
import re
import sys

# (label, compiled pattern). Labels are the only thing ever shown to the user.
PATTERNS = [
    ("Anthropic API 키", re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}")),
    ("OpenAI API 키", re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}")),
    ("Groq API 키", re.compile(r"gsk_[A-Za-z0-9]{20,}")),
    ("HuggingFace 토큰", re.compile(r"hf_[A-Za-z0-9]{20,}")),
    ("GitHub 토큰", re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,}")),
    ("AWS 액세스 키", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Google API 키", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("Slack 토큰", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("개인키 블록", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("JWT 토큰", re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("Bearer 토큰", re.compile(r"bearer\s+[A-Za-z0-9._~+/=-]{20,}", re.IGNORECASE)),
    ("접속 문자열의 비밀번호", re.compile(r"[a-z][a-z0-9+.-]*://[^\s:/@]+:[^\s@/]+@", re.IGNORECASE)),
    ("주민등록번호", re.compile(r"(?<!\d)\d{6}-[1-8]\d{6}(?!\d)")),
    ("카드번호", re.compile(r"(?<!\d)(?:\d{4}[- ]){3}\d{4}(?!\d)")),
    ("휴대전화 번호", re.compile(r"(?<!\d)01[016789]-?\d{3,4}-?\d{4}(?!\d)")),
]


def find_labels(prompt):
    return [label for label, pattern in PATTERNS if pattern.search(prompt)]


def main():
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        prompt = data.get("prompt", "")
        if not isinstance(prompt, str):
            return 0
    except Exception:
        return 0

    labels = find_labels(prompt)
    if not labels:
        return 0

    reason = (
        "프롬프트에 올리면 안 되는 정보가 있어 전송을 막았습니다: "
        + ", ".join(labels)
        + ". 값을 지우거나 가상 값으로 바꾼 뒤 다시 입력하세요."
    )
    result = {
        "decision": "block",
        "reason": reason,
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "suppressOriginalPrompt": True,
        },
    }
    # ensure_ascii keeps stdout safe on Windows code pages such as cp949.
    sys.stdout.write(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
