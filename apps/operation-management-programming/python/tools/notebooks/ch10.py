"""第 10 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter10.plot import plot_oc_curve
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch10_scipy_and_quality_control"

OC_CURVE = Interaction(
    plot_oc_curve,
    {
        "sample_size": IntRange(10, 100, 10, "抜取数 n"),
        "acceptance_number": IntRange(0, 5, 1, "合格判定個数 c"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(10, "SciPy と品質管理", "10-scipy-and-quality-control"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
sample_size = 50       # 抜取数 n。10 から 100 まで、10 刻み
acceptance_number = 1  # 合格判定個数 c。0 から 5 まで、1 刻み
""",
            parameters=True,
        ),
        markdown("## 管理図の線と、抜取検査の 2 つの危険"),
        code(
            """
from lib.chapter10.control_chart import load_inspection, xbar_r_limits
from lib.chapter10.sampling import consumer_risk, producer_risk

xbar, r = xbar_r_limits(load_inspection().tolist())
print(f"X̄ 管理図: {xbar.lower:.3f} 〜 {xbar.upper:.3f} mm")
print(f"R 管理図: {r.lower:.3f} 〜 {r.upper:.3f} mm")
# 不良率 1% を良いロット、10% を悪いロットとする
alpha = producer_risk(sample_size, acceptance_number, 0.01)
beta = consumer_risk(sample_size, acceptance_number, 0.1)
print(f"生産者危険 α: {alpha:.3f}、消費者危険 β: {beta:.3f}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter10.plot import plot_control_chart, plot_histogram, plot_oc_curve

display(plot_control_chart())
display(plot_histogram())
display(plot_oc_curve(sample_size, acceptance_number))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "抜取数と合格判定個数のつまみを動かして、OC 曲線の形と、"
            "題名の 2 つの危険（alpha と beta）の動きを見ます。"
        ),
        OC_CURVE.cell(),
        markdown(
            """
## 試してみよう

- 初期値（n 50、c 1）では、生産者危険は 0.089、消費者危険は 0.034 です
- c を 1 のまま n を 100 にすると、曲線は左に寄り、生産者危険は 0.264 に上がります
- n 100、c 3 にすると、生産者危険 0.018、消費者危険 0.008 で、どちらも小さくなります。
  その代わり、検査する個数は 2 倍です
"""
        ),
    ]


SPEC = NotebookSpec(cells, (OC_CURVE,))
