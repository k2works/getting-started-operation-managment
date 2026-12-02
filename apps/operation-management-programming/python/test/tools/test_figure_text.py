"""図の中の文字の規則。

日本語フォントがない環境（CI の Linux など）では、日本語が四角の記号になる。
そこで、図の中の文字は英語（ASCII）にして、日本語の説明は記事とノートブックに書く。
"""

import matplotlib.pyplot as plt
import pytest

from tools.figure_registry import FIGURES
from tools.figure_text import non_ascii_texts


@pytest.mark.parametrize("name", sorted(FIGURES))
def test_図の中の文字はASCIIだけ(name: str) -> None:
    assert non_ascii_texts(FIGURES[name]()) == []


@pytest.mark.filterwarnings("ignore:Glyph:UserWarning")
def test_規則は日本語の文字を見つける() -> None:
    figure, ax = plt.subplots()
    ax.set_title("貸借対照表")
    assert non_ascii_texts(figure) == ["貸借対照表"]
    plt.close(figure)
