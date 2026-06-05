"""
schemas.py — Pydantic 구조화 출력 스키마
Structured Output: response_format / output_type 으로 GPT 출력 제어
"""

from pydantic import BaseModel, Field
from typing import Optional


# ── 자소서 항목별 분석 결과 ─────────────────────────────────────────────────
class ResumeAnalysis(BaseModel):
    """
    /analyze 명령 시 GPT가 반환하는 구조화 분석 결과.
    5개 핵심 항목으로 자소서를 분해.
    """
    growth: str = Field(description="성장 경험 및 배움 분석")
    motivation: str = Field(description="지원 동기의 구체성 및 진정성 평가")
    aspiration: str = Field(description="입사 후 포부의 현실성 및 구체성 평가")
    experience: str = Field(description="직무 관련 경험의 연관성 평가")
    success_failure: str = Field(description="성공/실패 경험의 STAR 구조 여부 평가")
    overall_score: int = Field(description="종합 점수 (1~10)", ge=1, le=10)
    summary: str = Field(description="전체 요약 및 핵심 개선 방향")


# ── 6대 결함 탐지 결과 ──────────────────────────────────────────────────────
class DefectItem(BaseModel):
    """개별 결함 항목"""
    defect_type: str = Field(
        description="결함 유형: 추상표현 | 정량부재 | 키워드미스매치 | 자기자랑 | 일관성결여 | 공통템플릿"
    )
    original_sentence: str = Field(description="결함이 발견된 원문 문장")
    reason: str = Field(description="결함으로 판단한 이유")
    suggestion: str = Field(description="구체적 개선 제안")


class DefectReport(BaseModel):
    """
    6대 결함 탐지 보고서.
    defect_type 은 아래 6가지 중 하나:
      - 추상표현: 구체성 없는 모호한 표현
      - 정량부재: 수치/데이터 없는 서술
      - 키워드미스매치: 직무와 관련 없는 키워드
      - 자기자랑: 근거 없는 자기 칭찬
      - 일관성결여: 항목 간 내용 충돌
      - 공통템플릿: 어디서나 쓸 수 있는 범용 표현
    """
    defects: list[DefectItem] = Field(description="탐지된 결함 목록")
    defect_count: int = Field(description="총 결함 수")
    clean_sentences: list[str] = Field(description="결함 없는 우수 문장 목록")
    priority_fix: str = Field(description="가장 먼저 수정해야 할 결함 유형")


# ── 자소서 개선 결과 ────────────────────────────────────────────────────────
class ImprovedResume(BaseModel):
    """개선된 자소서 + 변경 설명"""
    improved_text: str = Field(description="개선된 자소서 전문")
    changes_summary: list[str] = Field(description="주요 변경 사항 목록")
    style_applied: str = Field(description="적용된 스타일 프리셋 이름")


# ── Triage 라우팅 결정 ──────────────────────────────────────────────────────
class TriageDecision(BaseModel):
    """Triage Agent 의 라우팅 결정 (내부 사용)"""
    intent: str = Field(
        description="사용자 의도: analyze | improve | question | other"
    )
    reason: str = Field(description="라우팅 이유")


# ── [Claude 주석] ─────────────────────────────────────────────────────────
# Claude API 에서도 동일한 Pydantic 모델 사용 가능:
# response = client.messages.create(
#     model="claude-opus-4-5",
#     system=system_prompt,
#     messages=[{"role": "user", "content": user_input}],
# )
# → Claude 는 현재 response_format 파라미터 미지원,
#   대신 프롬프트에 JSON 형식 명시 후 json.loads() 로 파싱
