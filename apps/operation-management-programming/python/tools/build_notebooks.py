"""Jupyter Notebook（notebooks/）を、書き出す。

    uv run python -m tools.build_notebooks            # すべて
    uv run python -m tools.build_notebooks ch01       # 名前を指定（前方一致）

各ノートブックは、(1) 説明、(2) 数字を書き換えるセル（Parameters）、(3) 各章の関数を
呼んで、結果を表示するセル、(4) 図、(5) スライダー、(6) 「試してみよう」の順にそろえる。
セルの並びは、章ごとに tools/notebooks/chNN.py に書く。
`試してみよう` に書く数値は、実際に実行して確かめた値だけにする。
"""

import sys
from pathlib import Path

from tools.notebook_builder import write
from tools.notebooks import (
    ch01,
    ch02,
    ch03,
    ch04,
    ch05,
    ch06,
    ch07,
    ch08,
    ch09,
    ch10,
    ch11,
    ch12,
    ch13,
    ch14,
    ch15,
    ch16,
    ch17,
    ch18,
    ch19,
    ch20,
)
from tools.sliders import NotebookSpec

NOTEBOOKS_DIR = Path(__file__).resolve().parents[1] / "notebooks"
NOTEBOOKS: dict[str, NotebookSpec] = {
    ch01.NAME: ch01.SPEC,
    ch02.NAME: ch02.SPEC,
    ch03.NAME: ch03.SPEC,
    ch04.NAME: ch04.SPEC,
    ch05.NAME: ch05.SPEC,
    ch06.NAME: ch06.SPEC,
    ch07.NAME: ch07.SPEC,
    ch08.NAME: ch08.SPEC,
    ch09.NAME: ch09.SPEC,
    ch10.NAME: ch10.SPEC,
    ch11.NAME: ch11.SPEC,
    ch12.NAME: ch12.SPEC,
    ch13.NAME: ch13.SPEC,
    ch14.NAME: ch14.SPEC,
    ch15.NAME: ch15.SPEC,
    ch16.NAME: ch16.SPEC,
    ch17.NAME: ch17.SPEC,
    ch18.NAME: ch18.SPEC,
    ch19.NAME: ch19.SPEC,
    ch20.NAME: ch20.SPEC,
}


def main() -> None:
    prefixes = sys.argv[1:]
    for name, spec in sorted(NOTEBOOKS.items()):
        if prefixes and not any(name.startswith(p) for p in prefixes):
            continue
        path = NOTEBOOKS_DIR / f"{name}.ipynb"
        write(path, spec.cells())
        print(f"生成: {path.name}")


if __name__ == "__main__":
    main()
