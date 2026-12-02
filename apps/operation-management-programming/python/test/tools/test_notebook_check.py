"""ノートブックの実行結果から、エラーを見つける部品のテスト。"""

from nbclient import NotebookClient

from tools.notebook_builder import code, new_notebook
from tools.notebook_check import find_errors

RAISING_SLIDER = """
from ipywidgets import IntSlider, interact

def boom(x: int) -> None:
    raise ZeroDivisionError("boom-marker")

_ = interact(boom, x=IntSlider(value=1, min=0, max=2))
"""


def _run(source: str, tmp_path: object) -> list[str]:
    notebook = new_notebook([code(source)])
    NotebookClient(
        notebook,
        timeout=60,
        kernel_name="python3",
        allow_errors=True,
        resources={"metadata": {"path": str(tmp_path)}},
    ).execute()
    return find_errors(notebook)


def test_スライダーの中の例外を見つける(tmp_path: object) -> None:
    assert _run(RAISING_SLIDER, tmp_path) == ["ZeroDivisionError: boom-marker"]


def test_セルの例外を見つける(tmp_path: object) -> None:
    assert _run("raise KeyError('x')", tmp_path) == ["KeyError: 'x'"]


def test_エラーがなければ空(tmp_path: object) -> None:
    assert _run("print(1)", tmp_path) == []
