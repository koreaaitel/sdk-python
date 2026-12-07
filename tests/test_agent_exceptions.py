# tests/test_agent_exceptions.py
from kat._exceptions import AgentError, AgentConnectionError


def test_agent_errors_are_public_on_kat_agent():
    import kat.agent

    assert kat.agent.AgentError is AgentError
    assert kat.agent.AgentConnectionError is AgentConnectionError


def test_agent_error_is_kat_error():
    from kat._exceptions import KATError
    err = AgentError("test")
    assert isinstance(err, KATError)


def test_agent_connection_error_is_agent_error():
    err = AgentConnectionError("ws failed")
    assert isinstance(err, AgentError)
    assert str(err) == "ws failed"
