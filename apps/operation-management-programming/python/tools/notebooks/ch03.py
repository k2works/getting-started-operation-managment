"""第 3 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import NotebookSpec

NAME = "ch03_containers_and_jan_code"


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(3, "リストと辞書、JAN コード", "03-containers-and-jan-code"),
        code(
            """
# --- Parameters: ここの文字を書き換えます ---
code = "4512345678906"   # 13 桁か 8 桁の JAN コード（架空の番号）
""",
            parameters=True,
        ),
        markdown("## チェックデジットを確かめる"),
        code(
            """
from lib.chapter03.jan import classify_jan, is_valid_jan, jan_check_digit

if is_valid_jan(code):
    print(f"{code} は正しいコードです")
else:
    print(f"{code} は正しくありません")
if code.isascii() and code.isdigit() and len(code) in [8, 13]:
    print(f"チェックデジットは {jan_check_digit(code[:-1])} のはずです")
if len(code) == 13 and is_valid_jan(code):
    print(classify_jan(code))
"""
        ),
        markdown("## 1 桁ずつ打ち間違えてみる"),
        code(
            """
caught = 0
for position in range(len(code) - 1):
    digit = int(code[position])
    wrong = code[:position] + str((digit + 1) % 10) + code[position + 1 :]
    if not is_valid_jan(wrong):
        caught += 1
print(f"{len(code) - 1} か所の打ち間違いのうち、{caught} か所を見破った")
"""
        ),
        markdown(
            """
## 試してみよう

- 初期値のコードは正しいコードで、日本の事業者のソースマーキングに分類されます
- 1 桁の打ち間違いは、12 か所すべてで見破れます
- 最後の 2 桁を入れ替えた `4512345678960` を試すと、正しくないと判定されます
- `2000000123455` を試すと、インストアマーキングに分類されます
"""
        ),
    ]


SPEC = NotebookSpec(cells)
