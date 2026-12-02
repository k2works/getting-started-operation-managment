"""Jupyter Notebook（notebooks/）のテスト。

- すべてのノートブックが、上から順に、エラーなく実行できる（スライダーの中も含む）
- 実行結果を保存していない（差分がきれい）
- 先頭のコードのセルが、「Parameters」（数字を書き換えるセル）の印を持つ
- 登録したノートブックだけがあり、記事から案内されている
- ノートブックを手で直していない（生成物と一致する）
"""

import glob
import os
import subprocess
import sys
from pathlib import Path
from typing import cast

import nbformat
import pytest
from nbclient import NotebookClient

from tools.build_notebooks import NOTEBOOKS, NOTEBOOKS_DIR
from tools.notebook_builder import write
from tools.notebook_check import find_errors

APP_DIR = NOTEBOOKS_DIR.parent
SERIES = APP_DIR.parent.name
ARTICLES_DIR = APP_DIR.parents[2] / "docs" / "article" / SERIES
PATHS = sorted(NOTEBOOKS_DIR.glob("*.ipynb"))


def _read(path: Path) -> nbformat.NotebookNode:
    return cast(nbformat.NotebookNode, nbformat.read(path, as_version=4))


def _code_cells(path: Path) -> list[nbformat.NotebookNode]:
    return [c for c in _read(path).cells if c.cell_type == "code"]


def test_登録したノートブックだけがある() -> None:
    assert PATHS
    assert [p.stem for p in PATHS] == sorted(NOTEBOOKS)


@pytest.mark.parametrize("path", PATHS, ids=lambda p: p.stem)
def test_ノートブックは実行結果を保存していない(path: Path) -> None:
    assert "widgets" not in _read(path).metadata
    for cell in _code_cells(path):
        assert cell.outputs == []
        assert cell.execution_count is None


@pytest.mark.parametrize("path", PATHS, ids=lambda p: p.stem)
def test_起動の案内は読者の前提にある道具だけで書く(path: Path) -> None:
    """読者が使うのは uv・pytest・JupyterLab だけ（Node.js は前提にない）。"""
    first = _read(path).cells[0].source
    assert "uv run jupyter lab --notebook-dir notebooks" in first
    assert "npm" not in first


@pytest.mark.parametrize("path", PATHS, ids=lambda p: p.stem)
def test_最初のコードのセルは数字を書き換えるセル(path: Path) -> None:
    assert _code_cells(path)[0].metadata.get("tags") == ["parameters"]


def test_ノートブックの実行テストは全体の制限を既定より広げている() -> None:
    """カーネルの起動を含む 1 件の全体に、既定（60 秒）では足りない。

    高負荷の中で全件を流すと、1 件が 60 秒を少し超えて失敗した（単独では数秒）。
    """
    marks = getattr(test_ノートブックは上から順にエラーなく実行できる, "pytestmark", [])
    limits = [m.args[0] for m in marks if m.name == "timeout"]
    assert limits
    assert limits[0] >= 180


@pytest.mark.timeout(180)
@pytest.mark.parametrize("path", PATHS, ids=lambda p: p.stem)
def test_ノートブックは上から順にエラーなく実行できる(path: Path) -> None:
    notebook = _read(path)
    client = NotebookClient(
        notebook,
        timeout=60,
        kernel_name="python3",
        resources={"metadata": {"path": str(NOTEBOOKS_DIR)}},
    )
    client.execute()
    assert find_errors(notebook) == []
    assert any(c.outputs for c in notebook.cells if c.cell_type == "code")


@pytest.mark.parametrize("path", PATHS, ids=lambda p: p.stem)
def test_ノートブックは記事から案内されている(path: Path) -> None:
    chapter = path.stem[2:4]
    articles = glob.glob(str(ARTICLES_DIR / f"{chapter}-*.md"))
    assert articles, f"{path.name}: 第 {chapter} 章の記事がない"
    assert path.name in Path(articles[0]).read_text(encoding="utf-8")


@pytest.mark.parametrize("path", PATHS, ids=lambda p: p.stem)
def test_準備のセルは競合するlibより自分のlibを優先する(
    path: Path, tmp_path: Path
) -> None:
    """別の場所の `lib` が先に読み込まれていても、この連載の `lib` を使う。"""
    (tmp_path / "lib").mkdir()
    (tmp_path / "lib" / "__init__.py").write_text("", encoding="utf-8")
    bootstrap = _code_cells(path)[1].source
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(tmp_path), str(APP_DIR)])}
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import lib\n"
            + bootstrap
            + "\nfrom lib.chapter01.productivity import productivity",
        ],
        cwd=NOTEBOOKS_DIR,
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("name", sorted(NOTEBOOKS))
def test_ノートブックは生成物と一致する(name: str, tmp_path: Path) -> None:
    """notebooks/ の中身が、tools/notebooks/ から作り直したものと同じであること。"""
    built = tmp_path / f"{name}.ipynb"
    write(built, NOTEBOOKS[name].cells())
    actual = (NOTEBOOKS_DIR / f"{name}.ipynb").read_text(encoding="utf-8")
    assert built.read_text(encoding="utf-8") == actual
