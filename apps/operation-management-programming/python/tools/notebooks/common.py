"""章ごとのノートブックに共通する部分（使い方の説明・先頭のセル）。"""

from nbformat.notebooknode import NotebookNode

from tools.notebook_builder import markdown

HOW_TO_RUN = (
    "**使い方**: メニューの Run → Run All Cells で、上から順に実行します。"
    "「スライダーで動かす」のつまみを動かすと、図が描き直されます。"
    "スライダーの初期値を変えるときは、「Parameters」のセルの数字を書き換えて、"
    "もう一度、上から順に実行します。\n\n"
    "起動: アプリのディレクトリ（`apps/operation-management-programming/python`）で "
    "`uv run jupyter lab --notebook-dir notebooks` を実行します。"
)


def title(number: int, name: str, article: str) -> NotebookNode:
    """先頭の説明のセル（章のタイトル、使い方、記事のパス）。"""
    return markdown(
        f"# 第 {number} 章 {name}: 数字を動かして確かめる\n\n"
        + HOW_TO_RUN
        + f"\n\n記事: `docs/article/operation-management-programming/{article}.md`"
    )
