# Resume Helper — 나만의 자소서 도우미

## 프로젝트 소개

OpenAI GPT-4o와 Agents SDK를 활용한 자기소개서 분석·개선 CLI 도우미입니다.
자기소개서를 입력하면 항목별 분석, 6대 결함 탐지, Few-shot 개선안을 제공하며, 5종의 피드백 스타일을 선택할 수 있습니다.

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

## 환경 설정

### 1. 의존성 설치

**uv 사용 (권장)**
```bash
uv sync
```

**pip 사용**
```bash
pip install openai openai-agents pydantic python-dotenv
```

### 2. API 키 설정

프로젝트 루트에 `.env` 파일을 생성하고 OpenAI API 키를 입력합니다.

```
OPENAI_API_KEY=sk-your-api-key-here
```

### 3. 실행

```bash
# uv 사용 (권장)
uv run python resume_helper.py

# 또는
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
| `formal` | 대기업 인사담당자 (기본값) | 논리·직무 적합성 엄격 평가 |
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

---

## 보안 주의사항

- `.env` 파일에 API 키를 저장하며, 이 파일은 `.gitignore`에 포함되어 있어 Git에 업로드되지 않습니다.
- API 키를 코드에 직접 하드코딩하지 마세요.
- 자기소개서 원문 등 개인정보가 포함된 파일은 `resumes/` 폴더에 보관하고, 해당 경로도 `.gitignore`에 등록되어 있습니다.
