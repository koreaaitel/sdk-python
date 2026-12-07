"""``clawops`` 는 ``koreaaitel`` 로 이름이 바뀌었다. 이 패키지는 옛 코드가 그대로 돌게 하는 얇은 껍데기다.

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
