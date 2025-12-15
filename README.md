# Claude Code Emoji Replacement Hook

Claude Code에서 생성되는 emoji를 자동으로 ASCII 문자열로 치환하여 환경에 관계없이 일관된 출력을 보장하는 hook 시스템입니다.

## 설정 및 사용법

본 Hook 시스템은 Claude Code의 `PostToolUse` hook을 활용하여 `Edit` 또는 `Write` 도구 사용 후 파일 내 emoji를 자동으로 ASCII 문자열로 변환합니다.

**설치:**

1.  프로젝트를 복제하거나 `.claude` 디렉토리를 프로젝트 루트에 복사:
    ```bash
    cp -r .claude /path/to/your/project/
    ```

2.  Hook 스크립트에 실행 권한 부여:
    ```bash
    chmod +x .claude/hooks/*.py
    ```

**3가지 주요 파일 설정:**

### 1. Hook 설정 (`.claude/settings.json`)

`PostToolUse` hook이 `Edit` 또는 `Write` 명령 후 `remove_emoji.py` 스크립트를 실행하도록 설정합니다.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": ".claude/hooks/remove_emoji.py"
          }
        ]
      }
    ]
  }
}
```

### 2. Emoji 치환 Hook 스크립트 (`.claude/hooks/remove_emoji.py`)

이 Python 스크립트는 파일 내용에서 emoji를 감지하고 미리 정의된 ASCII 문자열로 치환합니다. 한국어 문자는 보존하며, 모든 치환 내역은 `.claude/hook_debug.log`에 기록됩니다.

### 3. Emoji 사용 금지 정책 설정 (`CLAUDE.md`)

Claude Code가 처음부터 emoji를 생성하지 않도록 유도하는 정책을 추가합니다. 프로젝트 루트 또는 `~/.claude/CLAUDE.md` 파일에 다음 내용을 추가하세요:

```markdown
**[emojis exclusion]** Never use **emojis** — in text, comments, commits, or documentation.
```
이 정책은 불필요한 emoji 생성을 방지하여 Hook의 안정성을 높입니다.

## 동작 원리

Claude Code가 `Edit` 또는 `Write` 도구를 사용하여 파일을 작성하거나 수정할 때, `.claude/hooks/remove_emoji.py` Hook이 자동으로 실행됩니다. 이 Hook은 파일 내용에서 이모지를 검색하여 미리 정의된 ASCII 문자열로 치환하고, 모든 변경 내역을 `.claude/hook_debug.log` 파일에 기록합니다. 또한, `CLAUDE.md`에 이모지 사용 금지 정책을 설정하여 Claude가 처음부터 이모지를 생성하지 않도록 예방하는 접근 방식을 권장합니다.

## 사용 예시

다음은 Claude Code가 파일을 작성하거나 수정할 때, 본 Hook이 어떻게 Emoji를 ASCII 문자열로 치환하는지 보여주는 예시입니다.

**원본 파일 내용 (Claude Code 생성)**:

```text
[O] 작업 완료! [DEPLOY] 새로운 기능 배포 준비.  아직 WIP [WARN]
이것은 테스트 파일입니다. 
```

**Hook 적용 후 파일 내용**:

```text
[O] 작업 완료! [GO] 새로운 기능 배포 준비. [TOOL] 아직 WIP [WARN]
이것은 테스트 파일입니다. [O]
```

## 기술 상세

이 Hook은 정규표현식을 사용하여 정확한 이모지 유니코드 블록을 검출하고, 미리 정의된 매핑에 따라 이모지를 의미 있는 ASCII 문자열로 치환합니다. 이때 한국어 문자는 완벽하게 보존됩니다. 모든 치환 작업은 타임스탬프, 처리 파일 경로, 치환된 이모지 정보 및 횟수 등을 포함하여 `.claude/hook_debug.log` 파일에 상세히 기록되어 추적 및 디버깅에 활용될 수 있습니다. 파일 읽기/쓰기 및 JSON 파싱 오류에 대한 예외 처리도 포함되어 있습니다.

## 파일 구조

```
.
├── .claude/
│   ├── settings.json                  # Hook 설정
│   ├── hook_debug.log                 # Hook 실행 로그 (상세 치환 내역)
│   └── hooks/
│       └── remove_emoji.py            # PostToolUse hook (emoji 치환)
├── .gitignore
├── test_emoji.py                      # 테스트 파일 예시
├── test_log.md                        # 테스트 파일 예시
└── README.md
```

## 제한 사항

- Python 3.6 이상 필요
- UTF-8 인코딩 파일만 지원
- 바이너리 파일은 처리하지 않음
- 매우 큰 파일(수 MB 이상)의 경우 처리 시간이 소요될 수 있음

## 변경 이력

### 2025-12-15 (v2)
- 상세한 로그 시스템 구축
- `.claude/hook_debug.log` 파일에 치환 정보 자동 기록
- Unicode escape 코드 및 출현 횟수 추적 기능 추가
- 타임스탬프 기반 로그 형식 적용

### 2025-12-15 (v1)
- 한국어 문자 보존 기능 추가
- Emoji 검출 정규식 패턴 최적화
- 과도하게 넓은 Unicode 범위 (`\U00010000-\U0010ffff`) 제거
- 정확한 emoji Unicode 블록만 포함하도록 개선

## 라이선스

이 프로젝트는 테스트 및 개발 목적으로 제공됩니다.

## 참고

- [Claude Code Documentation](https://docs.anthropic.com/claude-code)
- [Hook System](https://docs.anthropic.com/claude-code/hooks)
- [Unicode Emoji Ranges](https://unicode.org/emoji/charts/full-emoji-list.html)
