"""
resume_helper.py — CLI 메인 실행 파일
실행: uv run python resume_helper.py  또는  python resume_helper.py
"""

import asyncio
import os
import sys

from dotenv import load_dotenv
from agents import Runner

from guardrails import check_input, check_style_input, GuardrailError
from styles import STYLES, DEFAULT_STYLE, display_style_menu, get_style_names
from prompts import build_system_prompt, cot_analyze, few_shot_improve, build_messages
from resume_agents import triage_agent, analysis_agent, improve_agent, defect_agent
from schemas import ResumeAnalysis, DefectReport, ImprovedResume

# ── [Claude 주석] ─────────────────────────────────────────────────────────
# import anthropic
# claude_client = anthropic.Anthropic()
# → Claude 는 Runner 대신 직접 client.messages.create() 호출
# ─────────────────────────────────────────────────────────────────────────

load_dotenv()

# ── 전역 상태 ─────────────────────────────────────────────────────────────────
current_style: str = DEFAULT_STYLE


# ══════════════════════════════════════════════════════════════════════════════
# 헬퍼 함수
# ══════════════════════════════════════════════════════════════════════════════

def get_system_prompt() -> str:
    """현재 스타일 프리셋으로 PCT 시스템 프롬프트 생성"""
    style = STYLES[current_style]
    return build_system_prompt(
        persona=style["persona"],
        task=style["task"],
    )


def print_separator(char: str = "─", width: int = 60) -> None:
    print(char * width)


def print_analysis(result: ResumeAnalysis) -> None:
    """ResumeAnalysis 구조화 결과 출력"""
    print_separator()
    print("자소서 분석 결과")
    print_separator()
    print(f"[성장 경험]  {result.growth}")
    print(f"[지원 동기]  {result.motivation}")
    print(f"[포    부]  {result.aspiration}")
    print(f"[직무 경험]  {result.experience}")
    print(f"[성공/실패]  {result.success_failure}")
    print_separator()
    print(f"종합 점수: {result.overall_score}/10")
    print(f"핵심 방향: {result.summary}")
    print_separator()


def print_defect_report(result: DefectReport) -> None:
    """DefectReport 결과 출력"""
    print_separator()
    print(f"결함 탐지 결과 — 총 {result.defect_count}개")
    print_separator()
    for i, d in enumerate(result.defects, 1):
        print(f"\n결함 {i}. [{d.defect_type}]")
        print(f"  원문: {d.original_sentence}")
        print(f"  이유: {d.reason}")
        print(f"  개선: {d.suggestion}")
    print_separator()
    if result.clean_sentences:
        print("우수 문장:")
        for s in result.clean_sentences:
            print(f"  - {s}")
    print(f"\n⚡ 최우선 수정: {result.priority_fix}")
    print_separator()


def print_improved(result: ImprovedResume) -> None:
    """ImprovedResume 결과 출력"""
    print_separator()
    print(f"개선된 자소서 (스타일: {result.style_applied})")
    print_separator()
    print(result.improved_text)
    print_separator()
    print("변경 사항:")
    for change in result.changes_summary:
        print(f"  • {change}")
    print_separator()


def multiline_input(prompt_text: str) -> str:
    """
    자소서 같은 긴 텍스트 입력용.
    'END' 단독 입력 시 종료.
    """
    print(prompt_text)
    print("(입력 완료 후 새 줄에 'END' 를 입력하세요)\n")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


# ══════════════════════════════════════════════════════════════════════════════
# 명령 핸들러
# ══════════════════════════════════════════════════════════════════════════════

def handle_help() -> None:
    print_separator()
    print("사용 가능한 명령어")
    print_separator()
    print("  /help      — 이 도움말 출력")
    print("  /style     — 피드백 스타일 변경")
    print("  /analyze   — 자소서 항목별 분석 + 종합 점수")
    print("  /defect    — 6대 결함 집중 탐지")
    print("  /improve   — 자소서 개선 (Few-shot 기반)")
    print("  /quit      — 종료")
    print_separator()
    print(f"현재 스타일: {STYLES[current_style]['name']}")
    print_separator()


def handle_style() -> None:
    global current_style
    print(display_style_menu())
    choice = input("\n스타일 입력> ").strip()
    try:
        validated = check_style_input(choice, get_style_names())
        current_style = validated
        print(f"\n스타일 변경: {STYLES[current_style]['name']}")
    except GuardrailError as e:
        print(f"[오류] {e}")


async def handle_analyze() -> None:
    """CoT 프롬프트 + analysis_agent 로 구조화 분석"""
    resume_text = multiline_input("분석할 자소서를 입력하세요:")
    try:
        safe_text = check_input(resume_text)          # ← Guardrail 먼저

        # messages 배열 구성 (system/user 분리)
        system_prompt = get_system_prompt()
        _messages = build_messages(system_prompt, cot_analyze(safe_text))

        # Agent 실행
        result = await Runner.run(analysis_agent, cot_analyze(safe_text))

        if isinstance(result.final_output, ResumeAnalysis):
            print_analysis(result.final_output)
        else:
            print(result.final_output)

    except GuardrailError as e:
        print(f"\n[입력 오류] {e}")
    except Exception as e:
        print(f"\n[실행 오류] {e}")


async def handle_defect() -> None:
    """6대 결함 집중 탐지"""
    resume_text = multiline_input("결함을 탐지할 자소서를 입력하세요:")
    try:
        safe_text = check_input(resume_text)          # ← Guardrail 먼저
        result = await Runner.run(defect_agent, safe_text)

        if isinstance(result.final_output, DefectReport):
            print_defect_report(result.final_output)
        else:
            print(result.final_output)

    except GuardrailError as e:
        print(f"\n[입력 오류] {e}")
    except Exception as e:
        print(f"\n[실행 오류] {e}")


async def handle_improve() -> None:
    """Few-shot 기반 자소서 개선"""
    resume_text = multiline_input("📄 개선할 자소서를 입력하세요:")
    try:
        safe_text = check_input(resume_text)          # ← Guardrail 먼저
        result = await Runner.run(improve_agent, few_shot_improve(safe_text))

        if isinstance(result.final_output, ImprovedResume):
            print_improved(result.final_output)
        else:
            print(result.final_output)

    except GuardrailError as e:
        print(f"\n[입력 오류] {e}")
    except Exception as e:
        print(f"\n[실행 오류] {e}")


async def handle_free_chat(user_input: str) -> None:
    """
    명령어가 아닌 일반 대화 → Triage Agent 로 라우팅.
    messages 배열에 system/user role 명시적 분리.
    """
    try:
        safe_input = check_input(user_input)          # ← Guardrail 먼저

        system_prompt = get_system_prompt()
        # messages 배열 (system/user role 분리)
        _messages = build_messages(system_prompt, safe_input)

        # [Claude 주석]
        # response = claude_client.messages.create(
        #     model="claude-opus-4-5",
        #     system=system_prompt,
        #     messages=[{"role": "user", "content": safe_input}],
        #     max_tokens=2048,
        # )
        # print(response.content[0].text)

        result = await Runner.run(triage_agent, safe_input)

        output = result.final_output
        if isinstance(output, (ResumeAnalysis,)):
            print_analysis(output)
        elif isinstance(output, DefectReport):
            print_defect_report(output)
        elif isinstance(output, ImprovedResume):
            print_improved(output)
        else:
            print(f"\n{output}")

    except GuardrailError as e:
        print(f"\n[입력 오류] {e}")
    except Exception as e:
        print(f"\n[실행 오류] {e}")


# ══════════════════════════════════════════════════════════════════════════════
# 메인 CLI 루프
# ══════════════════════════════════════════════════════════════════════════════

async def main() -> None:
    """비동기 CLI 메인 루프"""
    print_separator("═")
    print("나만의 자소서 도우미에 오신 것을 환영합니다!")
    print(f"  현재 스타일: {STYLES[current_style]['name']}")
    print("  /help 로 명령어를 확인하세요.")
    print_separator("═")

    while True:
        try:
            user_input = input("\n입력> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n종료합니다.")
            break

        if not user_input:
            continue

        if user_input == "/quit":
            print("종료합니다.")
            break
        elif user_input == "/help":
            handle_help()
        elif user_input == "/style":
            handle_style()
        elif user_input == "/analyze":
            await handle_analyze()
        elif user_input == "/defect":
            await handle_defect()
        elif user_input == "/improve":
            await handle_improve()
        elif user_input.startswith("/"):
            print(f"알 수 없는 명령어: {user_input}  (/help 로 확인)")
        else:
            await handle_free_chat(user_input)


def main_entry() -> None:
    """pyproject.toml scripts 진입점 (동기 래퍼)"""
    asyncio.run(main())


if __name__ == "__main__":
    # 환경변수 확인
    if not os.getenv("OPENAI_API_KEY"):
        print("[경고] OPENAI_API_KEY 가 설정되지 않았습니다.")
        print("  .env 파일에 OPENAI_API_KEY=sk-... 를 추가하거나")
        print("  환경변수로 직접 설정해주세요.\n")
        sys.exit(1)

    asyncio.run(main())
