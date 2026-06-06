# Week 8 회고 — 나만의 자소서 도우미


## 1. 프로젝트 개요

자기소개서 분석·개선 CLI 도우미를 구현하며 프롬프트 엔지니어링 핵심 기법을 실습했습니다.  
OpenAI GPT-4o를 메인 LLM으로 사용하고, Claude API 코드를 주석으로 병기하여 두 모델의 차이를 비교했습니다.

---

## 2. 적용한 PE 기법 및 배운 점

### 2-1. PCT 구조 (Persona / Context / Task)

`prompts.py`의 `build_system_prompt()` 함수에서 세 구역을 명시적으로 분리했습니다.

**배운 점**: Persona를 구체적으로 설정할수록(단순 "채용 담당자"보다 "15년 경력, 연 500명 검토") GPT의 응답 톤과 평가 기준이 실질적으로 달라졌습니다. Context 구역에 인젝션 방어 문구를 포함시키는 것이 자연스러운 위치임을 확인했습니다.

### 2-2. 프롬프트 인젝션 방어

시스템 프롬프트의 `[Context]` 구역에 역할 재정의 거부 문구를 삽입하고, `guardrails.py`에서 정규식 패턴으로 악의적 입력을 사전 차단하는 이중 방어를 구현했습니다.

**배운 점**: 프롬프트 레벨 방어(시스템 프롬프트)와 코드 레벨 방어(guardrails)를 분리하는 것이 유지보수에 유리합니다. 완벽한 방어는 어렵지만, 명시적 거부 문구만으로도 일반적인 인젝션 시도 대부분을 막을 수 있었습니다.

### 2-3. Zero-shot / CoT / Few-shot

세 가지 기법을 각각 다른 상황에 적용했습니다.

- **Zero-shot** (`zero_shot_analyze`): 빠른 1차 피드백, 지시만으로 충분한 상황
- **CoT** (`cot_analyze`): 6단계 분석 절차를 명시하여 체계적 결과 유도 → `/analyze` 기본값
- **Few-shot** (`few_shot_improve`): 6대 결함별 수정 전/후 예시 6쌍 → `/improve`에 적용

**배운 점**: CoT는 단계를 명시할수록 출력 구조가 예측 가능해졌습니다. Few-shot에서 예시의 품질이 결과 품질을 좌우하며, 나쁜 예시가 왜 나쁜지 설명하는 것이 단순 예시보다 효과적이었습니다.

### 2-4. Structured Output (Pydantic)

`schemas.py`에 `ResumeAnalysis`, `DefectReport`, `ImprovedResume` 3개의 Pydantic 모델을 정의하고, Agent의 `output_type` 파라미터로 연결했습니다.

**배운 점**: 출력 형식이 고정되면 후처리 코드가 단순해지고 오류가 줄었습니다. 필드에 `Field(description=...)` 주석을 추가하면 GPT가 더 정확한 값을 채워 넣는 것을 확인했습니다.

### 2-5. system / user 역할 분리

`build_messages()` 함수로 messages 배열을 항상 `role="system"` + `role="user"` 구조로 구성했습니다.

**배운 점**: system role과 user role을 명확히 분리하면 GPT가 지시 범위를 혼동하는 빈도가 줄었습니다. Claude는 `role="system"`을 messages 배열에 넣지 않고 별도의 `system=` 파라미터로 전달해야 한다는 API 설계 차이가 인상적이었습니다.

### 2-6. Agent instructions 역할 분리 + handoff_description

Triage Agent와 3개의 Specialist Agent가 각각 다른 `instructions`를 갖고, `handoff_description`으로 라우팅 힌트를 제공했습니다.

**배운 점**: `handoff_description`이 구체적일수록 Triage Agent의 라우팅 정확도가 높아졌습니다. "분석 요청 시 연결" 같은 일반적 설명보다 "분석·평가·점수 요청, '어떤지 봐줘' 포함" 같이 예시를 포함한 설명이 더 효과적이었습니다.

### 2-7. 기법 조합 효과

단일 기법보다 조합했을 때 품질 향상이 뚜렷했습니다.

- **CoT + Structured Output**: CoT로 6단계 분석을 유도하고 Pydantic으로 출력 형식을 고정하니, GPT가 분석 단계를 건너뛰지 않고 필드를 정확히 채웠습니다.
- **PCT + 스타일 프리셋**: Persona·Task를 교체하는 것만으로 응답 톤이 실질적으로 달라졌고, Context에 인젝션 방어를 고정해두니 별도 처리 없이 보안이 유지됐습니다.
- **Few-shot + Guardrails**: 입력 검증을 먼저 통과한 텍스트에만 Few-shot 개선을 적용하니 악의적 입력이 예시 패턴과 매칭되는 오동작을 방지할 수 있었습니다.

---

## 3. GPT vs Claude 비교 경험

| 항목 | OpenAI GPT-4o | Claude (anthropic SDK) |
|------|--------------|----------------------|
| system 프롬프트 전달 | messages 배열 `role="system"` | `system=` 별도 파라미터 |
| developer role | o1/o3 전용 (`role="developer"`) | 없음 (system으로 대체) |
| Structured Output | `response_format` / `output_type` | 프롬프트에 JSON 명시 후 파싱 |
| Agents SDK | `openai-agents` (Runner, handoffs) | anthropic-agents (별도 SDK) |

---

## 4. 한계점 및 개선 방향

**현재 한계**

- CLI 인터페이스만 제공하여 UX가 제한적입니다.
- Guardrails가 정규식 기반이라 창의적인 인젝션 우회 시도에 취약할 수 있습니다.
- 자소서 원문을 저장하지 않아 세션 간 히스토리가 없습니다.

**개선 방향**

- 대화 히스토리 저장 (SQLite 또는 JSON) 및 `/history` 명령 추가
- 웹 인터페이스 (Streamlit 또는 Gradio) 전환
- GPT 기반 입력 검증(Guardrails as LLM judge) 도입
- 직무별 키워드 DB 연동으로 `키워드미스매치` 탐지 정밀화
- 실제 합격 자소서 Few-shot 예시 확충

---

## 5. 결론

프롬프트 엔지니어링은 "좋은 프롬프트를 쓰는 기술"이 아니라 **LLM의 동작 원리를 이해하고 원하는 출력을 설계하는 시스템 엔지니어링**임을 배웠습니다. PCT 구조, CoT, Structured Output이 서로 보완적으로 작동할 때 품질이 가장 높았으며, Guardrails와 인젝션 방어는 서비스 신뢰성을 위한 필수 요소임을 확인했습니다.
