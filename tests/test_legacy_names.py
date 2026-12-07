"""0.x(clawops) 코드가 1.0 에서 그대로 도는지 — 옛 클래스 이름 별칭과 옛 로거 이름."""

from __future__ import annotations

import importlib
import logging
import subprocess
import sys
import textwrap
import warnings

import pytest

import koreaaitel
import koreaaitel.agent
from koreaaitel._compat import LEGACY_NAMES

# (모듈, 옛 이름) — 0.84.0 공개 이름과, 그 이름을 정의하던 비공개 모듈.
ALIASES = [
    ("koreaaitel", "ClawOps"),
    ("koreaaitel", "AsyncClawOps"),
    ("koreaaitel", "ClawOpsError"),
    ("koreaaitel", "ClawOpsErrorCode"),
    ("koreaaitel._client", "ClawOps"),
    ("koreaaitel._client", "AsyncClawOps"),
    ("koreaaitel._exceptions", "ClawOpsError"),
    ("koreaaitel._exceptions", "ClawOpsErrorCode"),
    ("koreaaitel.agent", "ClawOpsAgent"),
    ("koreaaitel.agent", "ClawOpsAgentOptions"),
    ("koreaaitel.agent._agent", "ClawOpsAgent"),
    ("koreaaitel.agent._agent", "ClawOpsAgentOptions"),
]
LIVEKIT_ALIASES = [
    ("koreaaitel.agent.livekit", "ClawOpsPhoneTools"),
    ("koreaaitel.agent.livekit", "ClawOpsAudioInput"),
    ("koreaaitel.agent.livekit", "ClawOpsAudioOutput"),
    ("koreaaitel.agent.livekit._toolset", "ClawOpsPhoneTools"),
    ("koreaaitel.agent.livekit._io", "ClawOpsAudioInput"),
    ("koreaaitel.agent.livekit._io", "ClawOpsAudioOutput"),
]


def _check_alias(module_name: str, old: str) -> None:
    module = importlib.import_module(module_name)
    new = LEGACY_NAMES[old]
    with pytest.warns(DeprecationWarning, match=f"{old} 의 새 이름은 {new}") as record:
        value = getattr(module, old)
    assert value is getattr(module, new)
    # 경고는 옛 이름을 쓴 줄(이 파일)을 가리킨다.
    assert record[0].filename == __file__
    assert old not in getattr(module, "__all__", [])


@pytest.mark.parametrize(("module_name", "old"), ALIASES)
def test_legacy_alias_is_same_object_with_warning(module_name: str, old: str) -> None:
    _check_alias(module_name, old)


@pytest.mark.parametrize(("module_name", "old"), LIVEKIT_ALIASES)
def test_legacy_livekit_alias(module_name: str, old: str) -> None:
    pytest.importorskip("livekit.agents")
    _check_alias(module_name, old)


def test_every_legacy_name_is_covered() -> None:
    covered = {old for _, old in ALIASES + LIVEKIT_ALIASES}
    assert covered == set(LEGACY_NAMES)


def test_from_import_warns_once() -> None:
    with warnings.catch_warnings(record=True) as record:
        warnings.simplefilter("always")
        from koreaaitel import ClawOps  # noqa: F401
        from koreaaitel.agent import ClawOpsAgent  # noqa: F401
    assert [str(w.message).split(" ")[0] for w in record] == ["ClawOps", "ClawOpsAgent"]
    assert all(w.category is DeprecationWarning and w.filename == __file__ for w in record)


def test_isinstance_and_except_with_legacy_names() -> None:
    with pytest.warns(DeprecationWarning):
        from koreaaitel import ClawOps, ClawOpsError

    client = koreaaitel.KAT(api_key="sk_test", account_id="AC1")
    assert isinstance(client, ClawOps)
    with pytest.raises(ClawOpsError):
        raise koreaaitel.KATError("boom")
    assert issubclass(koreaaitel.NotFoundError, ClawOpsError)
    assert issubclass(koreaaitel.agent.AgentError, ClawOpsError)


def test_unknown_name_still_raises() -> None:
    with pytest.raises(AttributeError):
        koreaaitel.ClawOpsNope  # noqa: B018
    with pytest.raises(ImportError):
        from koreaaitel.agent import ClawOpsNope  # noqa: F401


def test_new_names_do_not_warn() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        from koreaaitel import KAT, KATError  # noqa: F401
        from koreaaitel.agent import KATAgent  # noqa: F401


# ── 로거 ──────────────────────────────────────────────────────────────────────


def _run(code: str) -> str:
    """logging 전역 상태를 건드리므로 새 프로세스에서 돌린다."""
    result = subprocess.run(
        [sys.executable, "-c", textwrap.dedent(code)], capture_output=True, text=True, check=True
    )
    return result.stdout


def test_legacy_logger_level_and_handler_apply() -> None:
    out = _run(
        """
        import logging, sys
        h = logging.StreamHandler(sys.stdout)
        h.setFormatter(logging.Formatter("%(name)s|%(message)s"))
        # 0.x 설정: SDK import 전에 clawops.agent 에 레벨·핸들러.
        legacy = logging.getLogger("clawops.agent")
        legacy.setLevel(logging.DEBUG)
        legacy.addHandler(h)
        import koreaaitel.agent
        logging.getLogger("koreaaitel.agent").debug("agent")
        logging.getLogger("koreaaitel.agent.pipeline").debug("pipeline")
        logging.getLogger("koreaaitel").debug("top-hidden")  # clawops.agent 밖 → 루트 WARNING
        # SDK import 뒤에 설정해도 된다.
        logging.getLogger("clawops").setLevel(logging.INFO)
        logging.getLogger("clawops").addHandler(h)
        logging.getLogger("koreaaitel").info("top")
        """
    )
    assert out.splitlines() == [
        "koreaaitel.agent|agent",
        "koreaaitel.agent.pipeline|pipeline",
        "koreaaitel|top",
    ]


def test_new_logger_names_still_work() -> None:
    out = _run(
        """
        import logging, sys
        import koreaaitel.agent
        h = logging.StreamHandler(sys.stdout)
        logging.getLogger("koreaaitel.agent").setLevel(logging.DEBUG)
        logging.getLogger("koreaaitel.agent").addHandler(h)
        logging.getLogger("clawops.agent").setLevel(logging.ERROR)  # 새 이름 설정이 앞선다
        logging.getLogger("koreaaitel.agent.livekit").debug("x")
        """
    )
    assert out.splitlines() == ["x"]


def test_dict_config_naming_only_clawops_keeps_sdk_loggers() -> None:
    out = _run(
        """
        import logging.config
        import koreaaitel.agent
        logging.config.dictConfig({
            "version": 1,
            "handlers": {"o": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout"}},
            "loggers": {"clawops": {"level": "INFO", "handlers": ["o"]}},
        })
        logging.getLogger("koreaaitel.agent").info("kept")
        logging.config.dictConfig({"version": 1})  # 아무 이름도 없으면 꺼진다(표준 동작)
        logging.getLogger("koreaaitel.agent").warning("gone")
        """
    )
    assert out.splitlines() == ["kept"]


def test_caplog_on_new_name(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO, logger="koreaaitel.agent"):
        logging.getLogger("koreaaitel.agent").info("hello")
    assert "hello" in caplog.text


def test_legacy_names_reachable_through_incidental_modules():
    """0.84.0 에서 다른 모듈을 거쳐 보이던 옛 이름(webhooks·livekit._session)도 같은 객체다."""
    import importlib
    import warnings

    import koreaaitel
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        assert importlib.import_module("koreaaitel.webhooks").ClawOpsError is koreaaitel.KATError
