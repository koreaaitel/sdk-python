import importlib

import pytest


def test_koreaaitel_module_is_clawops():
    import clawops
    import koreaaitel

    assert koreaaitel.ClawOps is clawops.ClawOps
    assert koreaaitel.__version__ == clawops.__version__


def test_koreaaitel_submodules_alias_clawops():
    import clawops.agent as real_agent
    from koreaaitel.agent import ClawOpsAgent

    agent = importlib.import_module("koreaaitel.agent")
    assert agent is real_agent
    assert ClawOpsAgent is real_agent.ClawOpsAgent


def test_unknown_submodule_raises():
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("koreaaitel.does_not_exist")


@pytest.mark.parametrize("prefix", ["KOREAAITEL", "CLAWOPS"])
def test_client_reads_env(monkeypatch, prefix):
    from clawops import ClawOps

    for p in ("KOREAAITEL", "CLAWOPS"):
        for n in ("API_KEY", "ACCOUNT_ID", "BASE_URL"):
            monkeypatch.delenv(f"{p}_{n}", raising=False)
    monkeypatch.setenv(f"{prefix}_API_KEY", "sk_test")
    monkeypatch.setenv(f"{prefix}_ACCOUNT_ID", "ACtest")
    client = ClawOps()
    assert client._default_account_id == "ACtest"


def test_koreaaitel_env_wins(monkeypatch):
    from clawops import ClawOps

    monkeypatch.setenv("KOREAAITEL_API_KEY", "sk_new")
    monkeypatch.setenv("CLAWOPS_API_KEY", "sk_old")
    monkeypatch.setenv("KOREAAITEL_ACCOUNT_ID", "ACnew")
    monkeypatch.setenv("CLAWOPS_ACCOUNT_ID", "ACold")
    client = ClawOps()
    assert client._default_account_id == "ACnew"
