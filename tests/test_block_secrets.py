"""Tests for block_secrets.py. Every secret is assembled at runtime from fake parts,
so no key-shaped string is stored in the source (GitHub push protection scans it)."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "plugins" / "block-secrets" / "hooks" / "block_secrets.py"


def run_hook(stdin_bytes):
    return subprocess.run(
        [sys.executable, str(HOOK)], input=stdin_bytes, capture_output=True, timeout=10
    )


def run_prompt(prompt):
    return run_hook(json.dumps({"prompt": prompt}).encode("utf-8"))


X = "x" * 40
FAKE = {
    "Anthropic API 키": "sk-ant-" + X,
    "OpenAI API 키": "sk-" + X,
    "Groq API 키": "gsk_" + X,
    "HuggingFace 토큰": "hf_" + X,
    "GitHub 토큰": "ghp_" + "a" * 36,
    "AWS 액세스 키": "AKIA" + "A" * 16,
    "Google API 키": "AIza" + "a" * 35,
    "Slack 토큰": "xoxb-" + "1" * 12,
    "개인키 블록": "-----BEGIN " + "RSA PRIVATE KEY-----",
    "JWT 토큰": "eyJ" + "a" * 12 + ".eyJ" + "b" * 12 + "." + "c" * 12,
    "Bearer 토큰": "Bearer " + "t" * 24,
    "접속 문자열의 비밀번호": "postgres://user:" + "pw" + "@localhost/db",
    "주민등록번호": "900101-" + "1234567",
    "카드번호": "1234-5678-9012-" + "3456",
    "휴대전화 번호": "010-" + "0000-0000",
}


class BlockSecretsTest(unittest.TestCase):
    def test_each_pattern_blocks_and_hides_value(self):
        for label, value in FAKE.items():
            with self.subTest(label=label):
                proc = run_prompt("이 값 좀 봐줘: " + value)
                self.assertEqual(proc.returncode, 0)
                out = json.loads(proc.stdout.decode("utf-8"))
                self.assertEqual(out["decision"], "block")
                self.assertIn(label, out["reason"])
                self.assertTrue(out["hookSpecificOutput"]["suppressOriginalPrompt"])
                self.assertNotIn(value, proc.stdout.decode("utf-8"))
                self.assertNotIn(value, proc.stderr.decode("utf-8"))

    def test_plain_text_passes(self):
        for text in ["파이썬 리스트를 정렬하는 방법 알려줘", "버전은 2026-12-18, 포트는 8080", ""]:
            with self.subTest(text=text):
                proc = run_prompt(text)
                self.assertEqual(proc.returncode, 0)
                self.assertEqual(proc.stdout, b"")

    def test_broken_input_fails_open(self):
        for raw in [b"not json", b"", b'{"prompt": 123}', b"{}"]:
            with self.subTest(raw=raw):
                proc = run_hook(raw)
                self.assertEqual(proc.returncode, 0)
                self.assertEqual(proc.stdout, b"")


if __name__ == "__main__":
    unittest.main(verbosity=2)
