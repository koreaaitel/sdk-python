"""옛 PyPI 이름 ``clawops`` 얇은 패키지 — 두 wheel 을 빌드해 빈 venv 에 깔고 옛 import 를 전부 돌린다."""

from __future__ import annotations

import subprocess
import sys
import textwrap
import venv
from pathlib import Path

import pytest

pytest.importorskip("build")
pytest.importorskip("hatchling")

ROOT = Path(__file__).resolve().parents[1]

LEGACY_CODE = textwrap.dedent(
    """
    import warnings
    warnings.simplefilter("error")  # 옛 이름 말고는 경고가 없어야 한다
    import clawops, koreaaitel
    assert clawops is koreaaitel
    assert clawops.KAT is koreaaitel.KAT
    from importlib.metadata import version
    assert version("clawops") == version("koreaaitel") == clawops.__version__

    warnings.simplefilter("ignore", DeprecationWarning)
    from clawops import ClawOps, AsyncClawOps, ClawOpsError, ClawOpsErrorCode, APIError, WebhookVerificationError
    assert ClawOps is koreaaitel.KAT and AsyncClawOps is koreaaitel.AsyncKAT
    from clawops._exceptions import ClawOpsError as E2
    assert E2 is ClawOpsError is koreaaitel.KATError

    import clawops.agent, koreaaitel.agent
    from clawops.agent import ClawOpsAgent, ClawOpsAgentOptions, CallSession, function_tool
    from clawops.agent._agent import ClawOpsAgent as A2
    assert clawops.agent is koreaaitel.agent
    assert ClawOpsAgent is A2 is koreaaitel.agent.KATAgent

    import clawops.agent.pipeline.realtime as r, koreaaitel.agent.pipeline.realtime as r2
    assert r is r2
    from clawops.agent.pipeline import OpenAIRealtime
    import clawops.agent.livekit, clawops.agent.tracing, clawops.types, clawops.resources
    assert clawops.agent.livekit is koreaaitel.agent.livekit
    import sys
    assert sys.modules["clawops.agent"] is sys.modules["koreaaitel.agent"]

    try:
        raise koreaaitel.KATError("x")
    except ClawOpsError:
        pass
    print("ok")
    """
)


@pytest.fixture(scope="module")
def wheels(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("wheels")
    subprocess.run(
        [sys.executable, "-m", "build", "--wheel", "--no-isolation", "--outdir", str(out), str(ROOT)],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_koreaaitel.py"), str(out), "--no-isolation"],
        check=True,
        capture_output=True,
    )
    return out


def test_clawops_wheel_metadata(wheels: Path) -> None:
    import zipfile
    from runpy import run_path

    version = run_path(str(ROOT / "src/koreaaitel/_version.py"))["__version__"]
    # 코드 배포물 clawops: 0.84.0 과 같은 파일 소유 — koreaaitel 코드와 clawops 껍데기를 둘 다 담는다.
    (wheel,) = wheels.glob(f"clawops-{version}-*.whl")
    with zipfile.ZipFile(wheel) as zf:
        names = set(zf.namelist())
    assert "koreaaitel/__init__.py" in names and "koreaaitel/_client.py" in names
    assert "clawops/__init__.py" in names and "clawops/py.typed" in names
    assert "clawops/agent/__init__.pyi" in names
    # 껍데기 배포물 koreaaitel: 파일 없이 같은 버전 clawops 에 의존(extras 그대로 전달).
    (shell,) = wheels.glob(f"koreaaitel-{version}-*.whl")
    with zipfile.ZipFile(shell) as zf:
        shell_names = zf.namelist()
        metadata = zf.read(f"koreaaitel-{version}.dist-info/METADATA").decode()
    assert all(n.startswith(f"koreaaitel-{version}.dist-info/") for n in shell_names)
    assert f"Requires-Dist: clawops=={version}\n" in metadata
    assert f"Requires-Dist: clawops[agent]=={version}; extra == 'agent'" in metadata
    assert f"Requires-Dist: clawops[openai]=={version}; extra == 'openai'" in metadata


def test_legacy_imports_in_fresh_venv(wheels: Path, tmp_path: Path) -> None:
    env_dir = tmp_path / "venv"
    # 의존성(httpx·pydantic·aiohttp)은 지금 환경 것을 빌려 쓴다 — 네트워크 없이 돈다.
    # 두 패키지는 venv 에 wheel 로 깔리므로 이 저장소의 편집 설치보다 앞선다.
    venv.EnvBuilder(with_pip=True, system_site_packages=True).create(env_dir)
    python = env_dir / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    from runpy import run_path

    version = run_path(str(ROOT / "src/koreaaitel/_version.py"))["__version__"]
    # --ignore-installed: 바깥 환경에 깔린 옛 clawops·편집 설치 koreaaitel 을 「이미 있음」으로 보지 않게.
    subprocess.run(
        [str(python), "-m", "pip", "install", "-q", "--no-index", "--no-deps", "--ignore-installed",
         "--find-links", str(wheels), f"clawops=={version}", f"koreaaitel=={version}"],
        check=True,
    )
    result = subprocess.run(
        [str(python), "-c", LEGACY_CODE], capture_output=True, text=True, cwd=tmp_path
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ok"
    where = subprocess.run(
        [str(python), "-c", "import koreaaitel; print(koreaaitel.__file__)"],
        capture_output=True, text=True, check=True, cwd=tmp_path,
    )
    assert str(env_dir) in where.stdout, "venv 의 wheel 이 아니라 편집 설치를 import 했다"
