"""図の中の文字の規則（ASCII だけ）を調べる。

日本語フォントがない環境（CI の Linux など）では、日本語が四角の記号になる。
そこで、図の中の文字は英語（ASCII）にして、日本語の説明は記事とノートブックに書く。
"""

from matplotlib.figure import Figure
from matplotlib.text import Text


def non_ascii_texts(figure: Figure) -> list[str]:
    """図の中の文字のうち、ASCII でないもの（マイナス記号 − は許す）。"""
    figure.canvas.draw()
    return [
        t.get_text()
        for t in figure.findobj(Text)
        if isinstance(t, Text) and not t.get_text().replace("−", "-").isascii()
    ]
