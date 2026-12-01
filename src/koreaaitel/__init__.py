"""한국AI통신(koreaaitel.com) Python SDK.

`import koreaaitel` 은 `clawops` 패키지와 같은 모듈이다. `koreaaitel.agent`,
`koreaaitel.agent.pipeline` 같은 하위 모듈도 `clawops.*` 의 같은 객체를 가리킨다.
"""

from __future__ import annotations

import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import sys
from types import ModuleType

import clawops as _clawops
from clawops import *  # noqa: F401,F403
from clawops import __all__ as _clawops_all

__all__ = list(_clawops_all)
__version__ = _clawops.__version__

_PREFIX = __name__ + "."


class _AliasLoader(importlib.abc.Loader):
    def __init__(self, target: str) -> None:
        self._target = target

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> ModuleType:
        return importlib.import_module(self._target)

    def exec_module(self, module: ModuleType) -> None:
        return None


class _AliasFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if not fullname.startswith(_PREFIX):
            return None
        real = "clawops." + fullname[len(_PREFIX):]
        if importlib.util.find_spec(real) is None:
            return None
        return importlib.util.spec_from_loader(fullname, _AliasLoader(real))


if not any(isinstance(f, _AliasFinder) for f in sys.meta_path):
    sys.meta_path.insert(0, _AliasFinder())
