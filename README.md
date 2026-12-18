# block-secrets

Claude Code `UserPromptSubmit` 훅입니다. 프롬프트를 보내기 전에 API 키, 토큰, 개인정보로 보이는 값이 있는지 검사하고, 있으면 전송을 막습니다.

## 설치

Claude Code 안에서 두 줄을 입력합니다.

```
/plugin marketplace add <GitHub 계정>/block-secrets-hook
/plugin install block-secrets@block-secrets-hooks
```

설치 후 Claude Code를 다시 시작하고 `/hooks`에서 `UserPromptSubmit`에 등록되었는지 확인하세요.

## 사용 예시

프롬프트를 보내면 자동으로 검사됩니다. (별도 명령 없음)

예: 가짜 Groq 키가 든 프롬프트를 보내면 "프롬프트에 올리면 안 되는 정보가 있어 전송을 막았습니다: Groq API 키"라는 메시지와 함께 차단됩니다. 차단된 프롬프트는 Claude에게 전달되지 않고, 메시지에 키 값도 다시 표시되지 않습니다.

## 설치 전에 확인할 것

- 훅은 내 PC에서 코드를 실행합니다. 설치 전에 `plugins/block-secrets/hooks/block_secrets.py`를 읽어 보세요. 외부로 보내는 코드는 없고, 표준 라이브러리만 씁니다.
- Python 3이 필요합니다. 훅은 `python`을 먼저 찾고, 없으면 `python3`를 씁니다.
- 훅 명령은 bash로 실행됩니다. Windows에서는 Git for Windows(Git Bash)가 필요합니다. macOS는 기본 셸로 동작합니다.
- Windows에서 `python3`가 Microsoft Store 스텁이면 실행되지 않습니다. 이 경우 python.org에서 Python을 설치해 `python`이 PATH에 잡히게 하세요.
- macOS 동작은 작성자의 PC에서 확인하지 못했습니다. 문제가 있으면 알려 주세요.

## 검사 항목

| 구분 | 항목 |
|---|---|
| 인증 정보 | Anthropic, OpenAI, Groq, HuggingFace, GitHub, AWS, Google, Slack 키와 토큰 |
| 인증 정보 | 개인키 블록(`-----BEGIN ... PRIVATE KEY-----`), JWT, Bearer 토큰 |
| 인증 정보 | `scheme://user:비밀번호@host` 형태의 접속 문자열 |
| 개인정보 | 주민등록번호, 카드번호(16자리), 휴대전화 번호 |

감지하면 프롬프트를 처리하지 않고 어떤 종류가 감지되었는지만 알려 줍니다. 감지된 값은 메시지에 다시 출력하지 않습니다.

## 한계

- 패턴 검사입니다. 모르는 형식의 키는 놓칠 수 있고, 키처럼 보이는 일반 문자열은 잘못 막을 수 있습니다.
- 이메일, 계좌번호, 내부 IP, 수업 자료, 타인의 정보는 검사하지 않습니다. 사람이 판단해야 합니다.
- Claude가 `.env` 같은 파일을 직접 읽는 경로는 이 훅이 막지 않습니다. 이 훅은 프롬프트 입력만 봅니다.
- 차단해도 입력한 프롬프트가 세션 기록이나 프롬프트 히스토리에 남을 수 있습니다. 이미 입력한 키는 폐기하고 새로 발급하세요.

## 제거

```
/plugin uninstall block-secrets@block-secrets-hooks
```

## 테스트

```
python tests/test_block_secrets.py
```

테스트의 키와 개인정보는 모두 실행 중에 조립한 가상 값입니다.
