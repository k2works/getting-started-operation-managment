"""ノートブックの登録（tools/build_notebooks.py）のテスト。

章を足すとき、`tools/notebooks/chNN.py` を作って、`build_notebooks.py` に登録し忘れると、
ノートブックが作られない。登録の一覧が、ファイルの一覧と食い違ったら失敗する。
"""

from importlib import import_module
from pathlib import Path

from tools.build_notebooks import NOTEBOOKS

NOTEBOOK_DIR = Path(__file__).resolve().parents[2] / "tools" / "notebooks"


def _modules() -> list[tuple[str, object]]:
    return [
        (path.stem, import_module(f"tools.notebooks.{path.stem}"))
        for path in sorted(NOTEBOOK_DIR.glob("ch[0-9][0-9].py"))
    ]


def test_章ごとのノートブックの定義はすべて登録されている() -> None:
    modules = _modules()
    assert modules
    for stem, module in modules:
        assert module.NAME.startswith(f"{stem}_"), stem  # type: ignore[attr-defined]
        assert NOTEBOOKS.get(module.NAME) is module.SPEC, stem  # type: ignore[attr-defined]


def test_登録したノートブックは章ごとの定義のファイルがある() -> None:
    assert len(NOTEBOOKS) == len(_modules())
