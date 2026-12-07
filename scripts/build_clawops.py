"""옛 PyPI 이름 ``clawops`` 를 얇은 패키지로 빌드한다(SDK 모듈은 복사하지 않는다).

``pip install clawops`` 는 같은 버전의 ``koreaaitel`` 을 설치하고, ``import clawops`` 는 ``koreaaitel``
과 **같은 모듈**이 된다. ``clawops.agent``·``clawops.agent.livekit`` 같은 하위 모듈도 ``koreaaitel.*``
의 같은 객체를 가리킨다. extras 는 같은 이름으로 ``koreaaitel[...]`` 에 넘긴다.

    python scripts/build_clawops.py <출력 디렉터리> [--no-isolation]

``--no-isolation`` 은 ``python -m build`` 에 그대로 넘긴다(네트워크 없이 hatchling 이 깔린 환경에서 빌드).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from runpy import run_path

import tomllib  # 3.11+ — 발행·CI 는 3.12 로 돈다.

LEGACY_NAME = "clawops"

INIT = '''"""``clawops`` 는 ``koreaaitel`` 로 이름이 바뀌었다. 이 패키지는 옛 코드가 그대로 돌게 하는 얇은 껍데기다.

``import clawops`` 는 ``koreaaitel`` 과 같은 모듈이고, ``clawops.agent`` 같은 하위 모듈도
``koreaaitel.*`` 의 같은 객체다. 새 프로젝트는 ``pip install koreaaitel`` · ``import koreaaitel`` 을 권장한다.
"""

import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import sys

import koreaaitel as _koreaaitel

_PREFIX = __name__ + "."
_TARGET = "koreaaitel."


class _AliasLoader(importlib.abc.Loader):
    def __init__(self, target):
        self._target = target

    def create_module(self, spec):
        return importlib.import_module(self._target)

    def exec_module(self, module):
        return None


class _AliasFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if not fullname.startswith(_PREFIX):
            return None
        real = _TARGET + fullname[len(_PREFIX):]
        if importlib.util.find_spec(real) is None:
            return None
        return importlib.util.spec_from_loader(fullname, _AliasLoader(real))


if not any(getattr(f, "_clawops_alias", False) for f in sys.meta_path):
    _finder = _AliasFinder()
    _finder._clawops_alias = True
    sys.meta_path.insert(0, _finder)

# import 가 끝나면 import 문은 sys.modules 의 값을 돌려준다 — `import clawops` 는 koreaaitel 모듈 그 자체다.
sys.modules[__name__] = _koreaaitel
'''

# 타입 검사기용 스텁. 실행 중에는 쓰이지 않는다(위 __init__.py 가 koreaaitel 모듈로 바꿔 끼운다).
LEGACY_TYPED = {
    "": ["ClawOps = KAT", "AsyncClawOps = AsyncKAT", "ClawOpsError = KATError", "ClawOpsErrorCode = KATErrorCode"],
    "agent": ["ClawOpsAgent = KATAgent", "ClawOpsAgentOptions = KATAgentOptions"],
    "agent.livekit": [
        "ClawOpsPhoneTools = KATPhoneTools",
        "ClawOpsAudioInput = KATAudioInput",
        "ClawOpsAudioOutput = KATAudioOutput",
    ],
}


def _stub(package: str) -> str:
    target = "koreaaitel" + ("." + package if package else "")
    lines = [f"from {target} import *"]
    aliases = LEGACY_TYPED.get(package, [])
    if aliases:
        names = sorted({line.split(" = ")[1] for line in aliases})
        lines.append(f"from {target} import {', '.join(names)}")
        lines.extend(aliases)
    return "\n".join(lines) + "\n"


def build(destination: Path, *, no_isolation: bool = False) -> None:
    root = Path(__file__).resolve().parents[1]
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    version = run_path(str(root / "src/koreaaitel/_version.py"))["__version__"]
    name = project["name"]

    with tempfile.TemporaryDirectory() as work:
        staging = Path(work)
        pkg = staging / LEGACY_NAME
        pkg.mkdir()
        (pkg / "__init__.py").write_text(INIT, encoding="utf-8")
        (pkg / "py.typed").write_text("", encoding="utf-8")
        # 공개 하위 패키지마다 스텁(.pyi)을 둔다 — mypy 등이 `from clawops.agent import ClawOpsAgent` 를 이해한다.
        src = root / "src" / name
        for init in sorted(src.rglob("__init__.py")):
            rel = init.parent.relative_to(src)
            if any(part.startswith("_") for part in rel.parts):
                continue
            package = ".".join(rel.parts)
            stub_dir = pkg.joinpath(*rel.parts)
            stub_dir.mkdir(parents=True, exist_ok=True)
            (stub_dir / "__init__.pyi").write_text(_stub(package), encoding="utf-8")

        metadata = [
            "[build-system]",
            'requires = ["hatchling"]',
            'build-backend = "hatchling.build"',
            "",
            "[project]",
            f"name = {json.dumps(LEGACY_NAME)}",
            f"version = {json.dumps(version)}",
            "description = "
            + json.dumps(f"Renamed to {name} — this package installs {name} and keeps `import clawops` working."),
            f"requires-python = {json.dumps(project['requires-python'])}",
            f"license = {json.dumps(project['license'])}",
            'readme = "README.md"',
            "authors = ["
            + ", ".join(
                "{ " + ", ".join(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in a.items()) + " }"
                for a in project["authors"]
            )
            + "]",
            f"dependencies = {json.dumps([f'{name}=={version}'])}",
            "",
            "[project.urls]",
        ]
        metadata.extend(f"{label} = {json.dumps(url)}" for label, url in project["urls"].items())
        metadata.extend(["", "[project.optional-dependencies]"])
        for extra in project["optional-dependencies"]:
            metadata.append(f"{json.dumps(extra)} = {json.dumps([f'{name}[{extra}]=={version}'])}")
        metadata.extend(["", "[tool.hatch.build.targets.wheel]", f"packages = [{json.dumps(LEGACY_NAME)}]", ""])

        (staging / "pyproject.toml").write_text("\n".join(metadata), encoding="utf-8")
        (staging / "README.md").write_text(
            f"# clawops → {name}\n\n"
            f"이 패키지는 **`{name}`** 로 이름이 바뀌었습니다. 쓰던 코드와 설치 명령은 **그대로 계속 동작**합니다 — "
            f"`pip install clawops` 는 같은 버전의 `{name}` 을 설치하고, `import clawops`·`from clawops import ClawOps` "
            "도 그대로 씁니다(옛 이름은 경고만 냅니다).\n\n"
            f"새 프로젝트에는 `{name}` 을 권장합니다.\n\n"
            f"```bash\npip install {name}\n```\n\n"
            f"```python\nfrom {name} import KAT, AsyncKAT\nfrom {name}.agent import KATAgent\n```\n\n"
            "This package was renamed to `koreaaitel`. Existing code and install commands keep working; "
            "new projects should use `koreaaitel`.\n\n"
            "[Documentation](https://docs.koreaaitel.com) · [Source](https://github.com/koreaaitel/sdk-python)\n",
            encoding="utf-8",
        )
        shutil.copyfile(root / "LICENSE", staging / "LICENSE")
        command = [sys.executable, "-m", "build", "--wheel", "--outdir", str(destination), str(staging)]
        if no_isolation:
            command.append("--no-isolation")
        subprocess.run(command, check=True)


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve(), no_isolation="--no-isolation" in sys.argv[2:])
