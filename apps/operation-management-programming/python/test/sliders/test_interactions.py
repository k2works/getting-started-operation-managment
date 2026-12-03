"""全ノートブックのスライダーの検査。

ipywidgets は、スライダーを動かしたときの例外を画面に表示するだけで、ノートブックの
実行は失敗にしない。実行テストも初期値しか通らないので、描画の関数を直接呼んで確かめる。
"""

import ast
import inspect
import itertools
import math
from typing import cast

import matplotlib.pyplot as plt
import nbformat
import numpy as np
import pytest
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from tools.build_notebooks import NOTEBOOKS, NOTEBOOKS_DIR
from tools.figure_text import non_ascii_texts
from tools.sliders import Interaction, IntRange

# 端と中央の値の組合せの数の上限（超えるときは、仕様を分けるなどの見直しをする）
MAX_COMBINATIONS = 243

CASES = [
    pytest.param(name, interaction, id=f"{name}:{interaction.render.__name__}")
    for name, spec in sorted(NOTEBOOKS.items())
    for interaction in spec.interactions
]


def _parameters(name: str) -> dict[str, object]:
    """ノートブックの Parameters のセルに書いた値。"""
    notebook = nbformat.read(NOTEBOOKS_DIR / f"{name}.ipynb", as_version=4)
    first = next(c for c in notebook.cells if c.cell_type == "code")
    values: dict[str, object] = {}
    exec(first.source, {}, values)
    return values


def test_スライダーの仕様が1つ以上ある() -> None:
    assert CASES


@pytest.mark.parametrize(("name", "interaction"), CASES)
def test_引数の名前は描画の関数と一致する(name: str, interaction: Interaction) -> None:
    assert list(interaction.ranges) == list(
        inspect.signature(interaction.render).parameters
    )


@pytest.mark.parametrize(("name", "interaction"), CASES)
def test_初期値はParametersにあり範囲と刻みに合う(
    name: str, interaction: Interaction
) -> None:
    parameters = _parameters(name)
    for argument, spec in interaction.ranges.items():
        value = parameters[argument]
        expected_type = int if isinstance(spec, IntRange) else float
        assert type(value) is expected_type, argument
        assert spec.minimum < spec.maximum
        assert spec.minimum <= value <= spec.maximum
        # 初期値と最大値が、最小値から刻みの整数倍にある（小数は誤差を許す）
        for point in (value, spec.maximum):
            steps = (point - spec.minimum) / spec.step
            assert math.isclose(steps, round(steps), abs_tol=1e-9), argument


@pytest.mark.parametrize(("name", "interaction"), CASES)
def test_端と初期値のすべての組合せで図が描ける(
    name: str, interaction: Interaction
) -> None:
    parameters = _parameters(name)
    candidates = [
        sorted({spec.minimum, spec.maximum, cast(float, parameters[argument])})
        for argument, spec in interaction.ranges.items()
    ]
    assert math.prod(len(c) for c in candidates) <= MAX_COMBINATIONS
    for combination in itertools.product(*candidates):
        figure = interaction.render(*combination)
        assert isinstance(figure, Figure), combination
        heights = [
            patch.get_height()
            for ax in figure.axes
            for patch in ax.patches
            if isinstance(patch, Rectangle)
        ]
        values = [
            float(value)
            for ax in figure.axes
            for line in ax.lines
            for value in np.asarray(line.get_ydata())
        ]
        # 散布図の点（PathCollection など）の位置
        values += [
            float(value)
            for ax in figure.axes
            for collection in ax.collections
            for value in np.asarray(collection.get_offsets()).ravel()
        ]
        assert figure.axes, combination
        assert heights or values, combination
        assert all(math.isfinite(h) for h in [*heights, *values]), combination
        # 日本語フォントがない環境で、文字化けしない（ASCII だけ）
        assert non_ascii_texts(figure) == [], combination
        plt.close(figure)


def test_interactを呼ぶセルの数は登録した仕様の数と一致する() -> None:
    """登録を通さずに書いたスライダーは、上の検査を通らないので、許さない。"""
    for name, spec in NOTEBOOKS.items():
        notebook = nbformat.read(NOTEBOOKS_DIR / f"{name}.ipynb", as_version=4)
        calls = [
            node
            for cell in notebook.cells
            if cell.cell_type == "code"
            for node in ast.walk(ast.parse(cell.source))
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id.startswith("interact")
        ]
        assert len(calls) == len(spec.interactions), name
