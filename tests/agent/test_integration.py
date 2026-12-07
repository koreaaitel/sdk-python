"""전체 Agent 컴포넌트 통합 테스트 (실제 서버 연결 없이)."""

import pytest
from koreaaitel.agent import KATAgent
from koreaaitel.agent._session import CallSession
from koreaaitel.agent._tool import ToolRegistry
from koreaaitel.agent.pipeline.realtime._openai import OpenAIRealtime


def _make_session(**kwargs):
    return OpenAIRealtime(api_key="sk-openai-test", **kwargs)


def test_full_agent_setup():
    agent = KATAgent(
        api_key="sk_test",
        account_id="AC_test",
        from_="07012341234",
        session=_make_session(
            system_prompt="테스트 상담원입니다.",
            voice="nova",
            language="ko",
        ),
    )

    @agent.tool
    async def get_info(query: str) -> str:
        """정보를 조회합니다."""
        return f"결과: {query}"

    events_received = []

    @agent.on("call_start")
    async def on_start(call):
        events_received.append("start")

    @agent.on("call_end")
    async def on_end(call):
        events_received.append("end")

    assert "get_info" in agent._tool_registry
    schemas = agent._tool_registry.to_openai_tools()
    assert any(t["name"] == "get_info" for t in schemas)
    assert "call_start" in agent._event_handlers
    assert "call_end" in agent._event_handlers
    assert agent._session._config.voice == "nova"


@pytest.mark.asyncio
async def test_tool_execution_integration():
    registry = ToolRegistry()

    @registry.register
    async def add_numbers(a: int, b: int) -> str:
        """두 수를 더합니다."""
        return str(a + b)

    result = await registry.call("add_numbers", {"a": 2, "b": 3})
    assert result == "5"

    schemas = registry.to_openai_tools()
    assert schemas[0]["parameters"]["required"] == ["a", "b"]


@pytest.mark.asyncio
async def test_call_session_lifecycle():
    session = CallSession(
        call_id="CA_integ",
        from_number="01012345678",
        to_number="07012341234",
        account_id="AC_test",
    )

    events = []

    async def on_transcript(call, role, text):
        events.append(f"{role}:{text}")

    session.on("transcript", on_transcript)

    await session._emit("transcript", "user", "안녕하세요")
    await session._emit("transcript", "assistant", "네, 반갑습니다")

    assert events == ["user:안녕하세요", "assistant:네, 반갑습니다"]
    assert session.duration > 0


def test_agent_with_mcp_servers():
    from koreaaitel.agent.mcp import MCPServerStdio, MCPServerHTTP

    agent = KATAgent(
        api_key="sk_test",
        account_id="AC_test",
        from_="07012341234",
        session=_make_session(system_prompt="테스트"),
        mcp_servers=[
            MCPServerStdio("npx", args=["@mcp/server"]),
            MCPServerHTTP("https://mcp.example.com"),
        ],
    )
    assert len(agent._mcp_servers) == 2


def test_all_imports():
    from koreaaitel.agent import KATAgent, OpenAIRealtime, GeminiRealtime, Session
    from koreaaitel.agent._tool import ToolRegistry
    from koreaaitel.agent._session import CallSession
    from koreaaitel.agent._audio import pcm16_to_ulaw, ulaw_to_pcm16
    from koreaaitel.agent._control_ws import ControlWebSocket
    from koreaaitel.agent._media_ws import MediaWebSocket
    from koreaaitel.agent.pipeline import STT, LLM, TTS
    from koreaaitel.agent.pipeline.realtime._openai import OpenAIRealtime, OpenAIRealtimeConfig
    from koreaaitel.agent.pipeline.realtime._gemini import GeminiRealtime
    from koreaaitel.agent.mcp import MCPServerHTTP, MCPServerStdio, MCPClient
    # All imports successful
