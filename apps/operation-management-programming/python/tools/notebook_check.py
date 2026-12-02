"""実行したノートブックから、エラーを見つける。"""

from nbformat.notebooknode import NotebookNode


def _widget_outputs(notebook: NotebookNode) -> list[NotebookNode]:
    """ウィジェットの出力欄（interact の表示先）に出た出力を集める。

    interact の中の例外は、セルの出力ではなく、ウィジェットの状態に入る。
    """
    return [
        output
        for widgets in notebook.metadata.get("widgets", {}).values()
        for widget in widgets.get("state", {}).values()
        for output in widget.get("state", {}).get("outputs", [])
    ]


def find_errors(notebook: NotebookNode) -> list[str]:
    """セルの出力と、ウィジェットの出力欄のエラーを「種類: 内容」で返す。"""
    cell_outputs = [
        output
        for cell in notebook.cells
        if cell.cell_type == "code"
        for output in cell.outputs
    ]
    return [
        f"{output['ename']}: {output['evalue']}"
        for output in [*cell_outputs, *_widget_outputs(notebook)]
        if output["output_type"] == "error"
    ]
