# Claude Code Emoji Replacement Hook

Claude Code에서 생성되는 모든 파일의 emoji를 자동으로 ASCII 문자열로 치환하는 hook 시스템입니다.

## 개요

이 프로젝트는 Claude Code의 PostToolUse hook을 활용하여 다음 기능을 제공합니다:

1. **파일 작성/수정 시 emoji 자동 치환**: Edit 또는 Write 도구 사용 후 emoji를 의미 있는 ASCII 문자열로 변환
2. **상세한 로그 기록**: 모든 치환 작업을 타임스탬프와 함께 `.claude/hook_debug.log`에 기록
3. **결정성 보장**: 환경에 관계없이 항상 동일한 출력 생성으로 재현 가능한 개발 환경 제공

## 주요 구성 요소

### 1. Hook 설정 (`.claude/settings.json`)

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

### 2. Emoji 치환 Hook (`remove_emoji.py`)

Edit 또는 Write 도구 실행 후 자동으로 트리거되어 파일 내 emoji를 ASCII로 변환합니다.


**주요 기능:**
- 한국어 문자 완벽 보존
- Emoji 검출 패턴을 정확한 Unicode 블록으로 제한
- 상세한 로그 기록 (.claude/hook_debug.log)
- 각 emoji별 Unicode 코드 및 치환 정보 추적
- 출현 횟수 자동 집계

**결정성 강화:**
- Claude가 생성하는 emoji를 항상 일관된 ASCII 문자열로 치환
- 환경, 폰트, OS에 관계없이 동일한 출력 보장
- Emoji 렌더링 차이로 인한 불확실성 제거
- 모든 개발 환경에서 예측 가능하고 재현 가능한 결과 제공

### 3. Emoji 사용 금지 정책 설정

Claude Code가 emoji를 생성하지 않도록 하려면, 프로젝트 또는 사용자 레벨의 `CLAUDE.md` 파일에 다음 정책을 추가하세요.

**정책 추가 위치:**
- 프로젝트 레벨: `.claude/CLAUDE.md` 또는 `CLAUDE.md`
- 사용자 레벨: `~/.claude/CLAUDE.md`

**추가할 정책:**
```markdown
**[emojis exclusion]** Never use **emojis** — in text, comments, commits, or documentation.
```

이 정책을 추가하면 Claude Code가 처음부터 emoji를 생성하지 않아, hook이 emoji를 치환하는 과정에서 발생할 수 있는 내용 손실이나 깨짐을 방지하여 안전성을 강화합니다.

## 동작 원리

1. **파일 작성/수정 시**:
   - Claude Code가 Edit 또는 Write 도구 사용
   - `remove_emoji.py` hook이 자동 실행
   - 파일 내 emoji 검색 및 ASCII 문자열로 치환 (한국어는 보존)
   - 변경 사항이 있으면 파일 자동 저장
   - 치환 내역을 `.claude/hook_debug.log`에 기록

2. **예방적 접근 (권장)**:
   - `CLAUDE.md`에 emoji 금지 정책 추가 (위 섹션 3 참조)
   - Claude가 처음부터 emoji를 생성하지 않도록 유도
   - Hook 치환 과정에서의 내용 손실 방지 및 안전성 강화

## 사용 방법

### 설치

1. 프로젝트를 복제하거나 `.claude` 디렉토리를 프로젝트 루트에 복사:
   ```bash
   cp -r .claude /path/to/your/project/
   ```

2. Hook 스크립트에 실행 권한 부여:
   ```bash
   chmod +x .claude/hooks/*.py
   ```

## 사용 예시

다음은 Claude Code가 파일을 작성하거나 수정할 때, 본 Hook이 어떻게 Emoji를 ASCII 문자열로 치환하는지 보여주는 예시입니다.

**원본 파일 내용 (Claude Code 생성)**:

```text
✅ 작업 완료! 🚀 새로운 기능 배포 준비. 🚧 아직 WIP ⚠️
이것은 테스트 파일입니다. 👍
```

**Hook 적용 후 파일 내용**:

```text
[O] 작업 완료! [GO] 새로운 기능 배포 준비. [TOOL] 아직 WIP [WARN]
이것은 테스트 파일입니다. [O]
```

## 기술 상세

### Emoji 검출 알고리즘

정규표현식을 사용하여 정확한 emoji Unicode 블록만 검출:
- 이모티콘: U+1F600–U+1F64F
- 기호/픽토그램: U+1F300–U+1F5FF
- 교통/지도: U+1F680–U+1F6FF
- 보충 기호: U+1F900–U+1F9FF
- 기타 기호: U+2600–U+26FF
- 딩뱃: U+2700–U+27BF
- 기술 기호: U+2300–U+23FF

**한국어 보존:**
- 한글 음절 (U+AC00–U+D7A3) 보존
- 한글 자모 (U+1100–U+11FF, U+3130–U+318F) 보존
- 기타 CJK 문자 보존

### 치환 전략

1. **매핑 기반 치환**: 미리 정의된 EMOJI_REPLACEMENTS 딕셔너리 사용
2. **의미 보존**: 각 emoji를 의미적으로 가장 가까운 ASCII 표현으로 변환
3. **폴백 처리**: 매핑되지 않은 emoji는 완전히 제거

### 오류 처리

- 파일 읽기/쓰기 예외 처리
- JSON 파싱 오류 핸들링
- 디버그 정보를 stderr 및 로그 파일에 출력

### 로그 시스템

모든 emoji 치환 작업은 `.claude/hook_debug.log` 파일에 상세하게 기록됩니다.


**로그에 포함되는 정보:**
- 타임스탬프 (년-월-일 시:분:초)
- 처리된 파일의 전체 경로
- 총 치환 개수
- 각 emoji의 실제 문자와 Unicode escape 코드
- 치환된 ASCII 문자열
- 각 emoji의 출현 횟수

**로그 활용:**
- 어떤 파일에서 어떤 emoji가 사용되었는지 추적
- 자주 사용되는 emoji 패턴 분석
- Hook 동작 검증 및 디버깅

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
