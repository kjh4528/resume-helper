# Resume Helper — 나만의 자소서 도우미

> AI 기반 자기소개서 분석·개선 CLI 도구  
> 8주차 프롬프트 엔지니어링 미니 프로젝트

---

## 프로젝트 개요

OpenAI GPT + Agents SDK를 활용하여 자기소개서를 분석·개선해 주는 CLI 도우미입니다.  
PCT 프롬프트 구조, 6대 결함 탐지, Triage→Specialist 라우팅, 다중 스타일 피드백을 제공합니다.

---

## 기술 스택

| 항목 | 내용 |
|------|------|
| LLM | OpenAI GPT-4o (메인) + Claude 주석 병기 |
| Agent | openai-agents SDK (Triage + Specialist) |
| 스키마 | Pydantic v2 (Structured Output) |
| 환경 | Python 3.11+, uv |

---

## 프로젝트 구조

```
resume-helper/
├── .env                    ← API 키 (Git 미포함)
├── .gitignore
├── pyproject.toml          ← uv 프로젝트 설정
├── resume_helper.py        ← CLI 메인 실행 파일
├── resume_agents.py        ← Agent 정의 (Triage + Specialists)
├── prompts.py              ← PCT 프롬프트 + PE 기법 템플릿
├── styles.py               ← 스타일 프리셋 딕셔너리 (5종)
├── schemas.py              ← Pydantic 출력 스키마
├── guardrails.py           ← 입력 안전장치
├── examples.py             ← Few-shot 예시 데이터
├── README.md
└── week8_retrospective.md  ← 프로젝트 회고
```

---

## 환경 설정 (다른 컴퓨터에서 처음 실행 시)

### 1. uv 설치 (없는 경우)
```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. 프로젝트 의존성 설치
```bash
cd resume-helper
uv sync
```

### 3. .env 파일 생성
```bash
# resume-helper/ 폴더 안에 .env 파일 생성
echo "OPENAI_API_KEY=sk-your-api-key-here" > .env
```

---

## 실행 방법

```bash
# uv 사용 (권장)
uv run python resume_helper.py

# 또는 가상환경 활성화 후
source .venv/bin/activate      # macOS/Linux
.venv\Scripts\activate         # Windows
python resume_helper.py
```

---

## 명령어 목록

| 명령어 | 설명 |
|--------|------|
| `/help` | 명령어 목록 출력 |
| `/style` | 피드백 스타일 변경 (5종 선택) |
| `/analyze` | 자소서 항목별 분석 + 종합 점수 |
| `/defect` | 6대 결함 집중 탐지 |
| `/improve` | Few-shot 기반 자소서 개선 |
| `/quit` | 종료 |
| (일반 텍스트) | Triage Agent 가 자동 라우팅 |

---

## 스타일 프리셋

| 키 | 이름 | 특징 |
|----|------|------|
| `formal` | 대기업 인사담당자 ★기본 | 논리·직무 적합성 엄격 평가 |
| `creative` | 스타트업 컬처핏 | 개성·성장 가능성 중심 |
| `technical` | SW 직무역량 분석가 | 기술 스택·NCS 키워드 분석 |
| `mentor` | 취준생 멘토 | 격려 + 실행 가능한 피드백 |
| `interviewer` | 압박 면접 시뮬레이션 | 면접 취약 포인트 사전 점검 |

---

## 사용 예시

```
입력> /style
→ 스타일 선택 후 'technical' 입력

입력> /analyze
→ 자소서 붙여넣기 후 'END' 입력
→ 항목별 분석 + 종합 점수 출력

입력> /defect
→ 자소서 붙여넣기 후 'END' 입력
→ 6대 결함 탐지 보고서 출력

입력> /improve
→ 자소서 붙여넣기 후 'END' 입력
→ 개선된 자소서 + 변경 사항 목록 출력
```

---

## 적용된 프롬프트 엔지니어링 기법

- **PCT 구조**: Persona / Context / Task 구역 명시적 분리
- **프롬프트 인젝션 방어**: 역할 재정의 거부, 시스템 지시 공개 거부
- **Zero-shot**: 예시 없이 직접 분석 요청
- **CoT (Chain-of-Thought)**: 6단계 순서적 사고 유도
- **Few-shot**: 6대 결함별 수정 전/후 예시 제공
- **Structured Output**: Pydantic 스키마로 출력 형식 제어
- **system/user 역할 분리**: messages 배열 명시적 구성
- **Triage → Specialist**: Agent 라우팅 구조
