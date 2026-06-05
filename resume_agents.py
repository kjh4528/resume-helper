"""
resume_agents.py — OpenAI Agents SDK 기반 Agent 정의
Triage → Specialist 라우팅 구조
"""

from agents import Agent
from schemas import ResumeAnalysis, DefectReport, ImprovedResume
from prompts import (
    TRIAGE_INSTRUCTIONS,
    ANALYSIS_INSTRUCTIONS,
    IMPROVE_INSTRUCTIONS,
)

# ── [Claude 주석] ─────────────────────────────────────────────────────────
# Claude Agents SDK (anthropic-agents) 기준:
# from anthropic_agents import Agent as ClaudeAgent
# claude_analysis_agent = ClaudeAgent(
#     name="ResumeAnalysisAgent",
#     model="claude-opus-4-5",
#     system_prompt=ANALYSIS_INSTRUCTIONS,
# )
# ─────────────────────────────────────────────────────────────────────────


# ══════════════════════════════════════════════════════════════════════════════
# Specialist Agent 1 — 자소서 분석 (구조화 출력: ResumeAnalysis)
# ══════════════════════════════════════════════════════════════════════════════
analysis_agent = Agent(
    name="ResumeAnalysisAgent",
    instructions=ANALYSIS_INSTRUCTIONS,
    output_type=ResumeAnalysis,
    handoff_description=(
        "자기소개서 분석 전문가. "
        "'분석해줘', '평가해줘', '점수', '어떤지 봐줘' 등의 요청 시 연결. "
        "성장/동기/포부/경험/성공실패 항목 분석 + 6대 결함 탐지 + 종합 점수 반환."
    ),
)


# ══════════════════════════════════════════════════════════════════════════════
# Specialist Agent 2 — 자소서 개선 (구조화 출력: ImprovedResume)
# ══════════════════════════════════════════════════════════════════════════════
improve_agent = Agent(
    name="ResumeImproveAgent",
    instructions=IMPROVE_INSTRUCTIONS,
    output_type=ImprovedResume,
    handoff_description=(
        "자기소개서 개선 전문가. "
        "'수정해줘', '고쳐줘', '더 좋게', '다시 써줘', '개선' 등의 요청 시 연결. "
        "Few-shot 예시 기반으로 결함 문장을 개선하고 변경 사항을 설명."
    ),
)


# ══════════════════════════════════════════════════════════════════════════════
# Specialist Agent 3 — 결함 탐지 (구조화 출력: DefectReport)
# ══════════════════════════════════════════════════════════════════════════════
defect_agent = Agent(
    name="ResumeDefectAgent",
    instructions=(
        f"{ANALYSIS_INSTRUCTIONS}\n\n"
        "특히 6대 결함(추상표현/정량부재/키워드미스매치/자기자랑/일관성결여/공통템플릿) "
        "탐지에 집중하여 상세한 결함 보고서를 작성하십시오."
    ),
    output_type=DefectReport,
    handoff_description=(
        "결함 탐지 전문가. "
        "'결함', '문제점', '잘못된 부분', '6대 결함' 등의 요청 시 연결. "
        "결함 유형·원문 문장·이유·개선 제안이 포함된 상세 보고서 반환."
    ),
)


# ══════════════════════════════════════════════════════════════════════════════
# Triage Agent — 사용자 의도 분류 후 Specialist 로 handoff
# ══════════════════════════════════════════════════════════════════════════════
triage_agent = Agent(
    name="TriageAgent",
    instructions=TRIAGE_INSTRUCTIONS,
    handoffs=[analysis_agent, improve_agent, defect_agent],
    handoff_description=(
        "자소서 도우미의 접수 담당. "
        "사용자 요청을 분석하여 적절한 전문가 Agent 에게 라우팅."
    ),
)


if __name__ == "__main__":
    # Agent 구조 확인용
    print("=== Agent 구조 ===")
    print(f"Triage     : {triage_agent.name}")
    print(f"  └─ handoffs: {[h.name for h in triage_agent.handoffs]}")
    print(f"\nSpecialists:")
    for agent in [analysis_agent, improve_agent, defect_agent]:
        print(f"  - {agent.name} (output: {agent.output_type.__name__ if agent.output_type else 'str'})")
