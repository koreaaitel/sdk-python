#!/usr/bin/env python3
"""OpenAI GPT-Live(전이중 음성 모델)로 내 070 번호의 전화를 받는 음성 에이전트.

GPT-Live 는 듣는 동시에 말하고, 언제 말을 시작하고 멈출지 스스로 정한다. 도구는 음성 모델이 아니라
백엔드 Responses 모델(기본 gpt-5.6-luna)이 부른다 — ``@agent.tool`` 은 그대로 쓰면 된다.

── 설치 ──────────────────────────────────────────────────────────
    pip install 'koreaaitel[agent]'

── 환경변수 ──────────────────────────────────────────────────────
    export KOREAAITEL_API_KEY="sk_..."        # 필수
    export KOREAAITEL_ACCOUNT_ID="AC..."      # 필수
    export KOREAAITEL_FROM="07012341234"      # 필수 (전화를 받을 내 번호)
    export OPENAI_API_KEY="sk-..."            # 필수 (GPT-Live 는 유료 등급 키가 필요하다)

── 실행 ──────────────────────────────────────────────────────────
    python examples/gpt_live_agent.py

KOREAAITEL_FROM 번호로 전화를 걸면 에이전트가 먼저 인사한다. Ctrl+C 로 종료.
"""

from __future__ import annotations

import asyncio
import logging
import os

from koreaaitel.agent import BuiltinTool, ClawOpsAgent, GPTLive

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("gpt-live-example")

SYSTEM_PROMPT = (
    "당신은 '클로숍 카페'의 전화 상담원입니다. 첫 인사는 「클로숍 카페입니다, 무엇을 도와드릴까요?」입니다. "
    "짧고 자연스러운 존댓말로 응대하세요. 영업시간 질문은 확인한 뒤에 답하세요. "
    "손님이 작별 인사를 하면 인사하고 통화를 끝내세요."
)


def main() -> None:
    from_number = os.environ.get("KOREAAITEL_FROM")
    if not from_number:
        raise SystemExit("KOREAAITEL_FROM 환경변수를 설정하세요 (전화를 받을 번호).")

    agent = ClawOpsAgent(
        from_=from_number,
        # 통화마다 새 세션 — 동시 통화를 받아도 대화가 섞이지 않는다.
        session_factory=lambda: GPTLive(
            system_prompt=SYSTEM_PROMPT,
            model="gpt-live-1.1",  # 기본값
            voice="noeul",  # 한국어 음성(기본값)
            backend_model="gpt-5.6-luna",  # 도구를 부르는 백엔드 모델(기본값)
        ),
        builtin_tools=[BuiltinTool.HANG_UP],
    )

    @agent.tool
    async def get_business_hours(day: str) -> str:
        """요일별 영업시간을 알려준다.

        Args:
            day: 요일 (예: '월요일', '토요일')
        """
        if day in ("토요일", "일요일"):
            return f"{day}은 휴무입니다."
        return f"{day}은 오전 9시부터 오후 6시까지 영업합니다."

    @agent.on("call_start")
    async def _on_start(call) -> None:
        log.info("통화 시작: %s -> %s", call.from_number, call.to_number)

    @agent.on("transcript")
    async def _on_transcript(call, role, text) -> None:
        log.info("[transcript] %s: %s", role, text)

    @agent.on("call_end")
    async def _on_end(call) -> None:
        log.info("통화 종료: %s (%.1fs)", call.call_id, call.duration)

    asyncio.run(agent.serve())


if __name__ == "__main__":
    main()
