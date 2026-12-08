"""PyPI `koreaaitel` 배포물을 빌드한다 — 코드 없이 같은 버전의 `clawops` 에 의존하는 껍데기.

코드는 `clawops` 배포물에 있다(pyproject.toml 의 packages 주석 참고 — 0.84.0 과 같은 파일 소유 구조여야
`pip install -U` 가 깨지지 않는다). extras 는 같은 이름으로 `clawops[...]` 에 넘긴다.

    python scripts/build_koreaaitel.py <출력 디렉터리> [--no-isolation]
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


def build(destination: Path, *, no_isolation: bool = False) -> None:
    root = Path(__file__).resolve().parents[1]
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    version = run_path(str(root / "src/koreaaitel/_version.py"))["__version__"]
    code_dist = project["name"]
    with tempfile.TemporaryDirectory() as work:
        staging = Path(work)
        metadata = [
            "[build-system]",
            'requires = ["hatchling"]',
            'build-backend = "hatchling.build"',
            "",
            "[project]",
            'name = "koreaaitel"',
            f"version = {json.dumps(version)}",
            f"description = {json.dumps(project['description'], ensure_ascii=False)}",
            f"requires-python = {json.dumps(project['requires-python'])}",
            f"license = {json.dumps(project['license'])}",
            'license-files = ["LICENSE"]',
            'readme = "README.md"',
            f"authors = {json.dumps(project['authors'], ensure_ascii=False)}".replace('"name":', "name =").replace('"email":', "email =").replace("{", "{ ").replace("}", " }"),
            f"classifiers = {json.dumps(project['classifiers'])}",
            f"dependencies = {json.dumps([f'{code_dist}=={version}'])}",
            "",
            "[project.urls]",
        ]
        metadata.extend(f"{label} = {json.dumps(url)}" for label, url in project["urls"].items())
        metadata.extend(["", "[project.optional-dependencies]"])
        for extra in project["optional-dependencies"]:
            metadata.append(f"{json.dumps(extra)} = {json.dumps([f'{code_dist}[{extra}]=={version}'])}")
        metadata.extend(["", "[tool.hatch.build.targets.wheel]", "bypass-selection = true", ""])
        (staging / "pyproject.toml").write_text("\n".join(metadata), encoding="utf-8")
        shutil.copyfile(root / "README.md", staging / "README.md")
        shutil.copyfile(root / "LICENSE", staging / "LICENSE")
        cmd = [sys.executable, "-m", "build", "--wheel", "--outdir", str(destination), str(staging)]
        if no_isolation:
            cmd.append("--no-isolation")
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        raise SystemExit("usage: python scripts/build_koreaaitel.py <출력 디렉터리> [--no-isolation]")
    build(Path(args[0]).resolve(), no_isolation="--no-isolation" in sys.argv[1:])
