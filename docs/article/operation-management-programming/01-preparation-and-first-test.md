---
type: Article
title: "第 1 章: 準備とはじめてのテスト"
description: "生産性・歩留り・稼働率の 3 つの式を関数にして、pytest でテストを先に書きながら最初のプログラムを作る。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-02T00:00:00Z }
---

# 第 1 章: 準備とはじめてのテスト

## 1.1 この章の地図

この章では、工場の働きぶりを測る 3 つの式、**生産性**・**歩留り**・**稼働率** を、Python の関数にします。そして、テストを先に書いてから関数を作る手順（テスト駆動開発、TDD）を体験します。

![投入した材料と、製品とロスの関係](images/ch01-yield.png)

図は、材料を 120 kg 投入して、製品が 90 kg、ロス（製品にならなかった分）が 30 kg だった例です。左の列が投入した材料（Material）、右の列が製品（Output）とロス（Loss）で、2 つの列の高さは同じになります。題名の `Yield` は歩留りです。図の中の文字は英語にしています（日本語のフォントがない環境でも、表示できるようにするためです）。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 生産性、歩留り、稼働率 |
| 新しく使う Python | pytest（`def test_…` と `assert`）。関数、型ヒント、割り算、`if`、例外は、読み方の紹介だけです（1.5 の表。詳しくは第 2・4・5・6 章） |
| 完成形 | 生産性・歩留り・稼働率を求める 3 つの関数と、そのテスト |
| ファイル | 実装: `lib/chapter01/productivity.py`、`lib/chapter01/plot.py`（図）／テスト: `test/chapter01/test_productivity.py`、`test/chapter01/test_plot.py`（自分で書くときは、`practice/chapter01/` に、同じ名前で作ります） |
| 前提 | なし。生産管理とプログラミングの知識は要りません |

### 式とコードの対応

| 運営管理の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 産出量 | 作り出したものの量。製品の個数や重さ | `output` |
| 投入量 | 作るために使ったものの量。人数、時間、材料など | `inputs` |
| 生産性 | 投入量 1 単位当たりの産出量 | `productivity` 関数の戻り値 |
| 歩留り | 投入した主原材料のうち、製品になった割合 | `yield_rate` 関数の戻り値。材料の量は `material` |
| 稼働率 | 利用できる時間のうち、実際に稼働した時間の割合 | `operating_rate` 関数の戻り値。時間は `operating`、`available` |

## 1.2 環境を準備する

### 必要なもの

| 必要なもの | 説明 |
| :--- | :--- |
| ターミナル | コマンドを打ち込む画面。Windows は「PowerShell」、macOS は「ターミナル」を、検索して開きます |
| Git | サンプルコードを入手するための道具。無いときは、ZIP ファイルでも入手できます（後述） |
| uv | Python と、必要なライブラリを用意する道具。次の手順でインストールします |
| エディタ | コードを書くための道具。[VS Code](https://code.visualstudio.com/) などをお勧めします |

Python 本体を、先に入れておく必要はありません。uv が、必要な版（Python 3.12）を、自動で用意します。初回は、ダウンロードのために、インターネットへの接続が必要で、時間がかかります。

### コマンドの実行のしかた

この記事のコマンドは、コードブロックの内容を、そのままターミナルに貼り付けて、Enter キーを押して実行します。`$` や `>` のようなプロンプトの記号は、書いていません。

### uv をインストールする

Windows の PowerShell では、次のコマンドを実行します。

```bash
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

macOS と Linux では、次のコマンドを実行します。

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

どちらも、インターネット上のスクリプトを実行するコマンドです。実行する前に、[公式の案内](https://docs.astral.sh/uv/getting-started/installation/) に同じコマンドが書かれていることを確かめてください。インストールしたら、ターミナルを開き直して、バージョンが表示されることを確かめます。

```bash
uv --version
```

### サンプルコードを入手する

```bash
git clone https://github.com/k2works/getting-started-operation-managment.git
```

Git が無いときは、[リポジトリのページ](https://github.com/k2works/getting-started-operation-managment) の「Code」ボタンから「Download ZIP」を選んで入手し、展開します。

### テストが動くことを確かめる

サンプルコードは、`apps/operation-management-programming/python/` にあります。そこへ移動して、ライブラリを用意し、第 1 章の完成形のテストを実行します（ZIP で入手したときは、1 行目のフォルダの名前を、展開したフォルダの名前に置き換えます）。

```bash
cd getting-started-operation-managment/apps/operation-management-programming/python
```

```bash
uv sync
```

```bash
uv run pytest test/chapter01
```

```text
17 passed
```

実際の画面には、ほかに、実行した場所やかかった時間も表示されます。この記事では、結果の行だけを載せます。この先のコマンドは、すべて `apps/operation-management-programming/python/` で実行します。

### 完成形と、自分のコード

準備の確認で、テストが**最初から通った**のは、リポジトリに、完成した実装とテストが入っているからです。

| ディレクトリ | 中身 | 使い方 |
| :--- | :--- | :--- |
| `lib/chapterNN/` | 各章の完成した実装 | 答え合わせ用。自分のコードを書き終えてから開く |
| `test/chapterNN/` | 各章の完成したテスト | 答え合わせ用 |
| `practice/chapterNN/` | **自分のコードを書く場所** | 章ごとに、自分で作る |

完成形を写すだけでは、テストを先に書く体験になりません。先に自分で考えて、書いてから、`lib/` と `test/` を開いて、答え合わせをしてください。

## 1.3 予想する

コードを読む前に、次の問いに自分で答えてみてください。紙に書くのがお勧めです。

1. 作業者 4 人のラインで、1 日に 200 個の製品を作りました。作業者 1 人当たりの生産性は、何個ですか
2. 材料を 80 kg 投入して、製品が 68 kg できました。歩留りは、いくつですか
3. 1 日に設備を使える時間は 480 分です。そのうち 60 分、故障で止まりました。稼働率は、いくつですか

## 1.4 生産の働きぶりを測る考え方

**生産**とは、材料などの投入したものを、より価値の高い製品に変えることです。工場の管理では、作ったものの良し悪しを、主に 3 つの目標で測ります。

| 目標 | 意味 | この連載で扱う主な章 |
| :--- | :--- | :--- |
| Q（Quality、品質） | 求められる品質の製品を作る | 第 10 章（管理図と抜取検査） |
| C（Cost、コスト） | 少ない費用で作る | 第 1 章（生産性と歩留り）、第 7 章（在庫の費用） |
| D（Delivery、納期と数量） | 必要な時に、必要な数だけ作る | 第 6 章（MRP）、第 14・15 章（日程の計画） |

3 つは、互いにぶつかることがあります（品質を上げると、コストが上がる、など）。どれか 1 つでなく、つり合いを取ることが大切です。この 3 つに、P（生産性）、S（安全性）、M（意欲）、E（環境）を加えて、**PQCDSME** と呼ぶこともあります。

生産に投入するものは、人（Man）、機械（Machine）、材料（Material）、方法（Method）の 4 つに分けて考えます。英語の頭文字から **4M** と呼びます。この章の 3 つの式は、4M のどれを投入量にするかで分けられます。

| 式 | 投入量にするもの | 式 |
| :--- | :--- | :--- |
| 生産性 | 人（人数・作業時間）、機械、材料など、何でもよい | 産出量 ÷ 投入量 |
| 歩留り | 材料（主原材料の量） | 製品の量 ÷ 投入した主原材料の量 |
| 稼働率 | 機械や人の時間 | 稼働した時間 ÷ 利用できる時間 |

3 つとも、「出てきたもの ÷ 入れたもの」の形をしています。ただし、歩留りと稼働率は、**1 を超えない** という前提があります。材料より重い製品はできませんし、使える時間より長く動くこともできません。生産性には、その上限がありません（4 人で 200 個なら、1 人当たり 50 個です）。

ここで扱う式の言葉は、この記事の定義です。工場によって、何を投入量や時間に数えるか（段取りの時間を稼働に含めるか、など）が違うので、使うときは、その工場の決まりを確かめてください。

### 効率を上げる考え方

生産性を上げるための、基本の考え方も、名前だけ紹介します。詳しくは、使う章で扱います。

| 名前 | 内容 |
| :--- | :--- |
| 3S | 単純化（Simplification）・標準化（Standardization）・専門化（Specialization） |
| 5S | 整理（要らない物を捨てる）・整頓（使う物を決めた場所に置く）・清掃（汚れを取る）・清潔（3 つを保つ）・躾（決めたことを守る） |
| ECRS | 改善を、やめる（Eliminate）→ 一緒にする（Combine）→ 入れ替える（Rearrange）→ 単純にする（Simplify）の順に考える（第 5 章） |

## 1.5 プログラミング

### コードの読み方（最小限）

読むために、最低限の対応を表にします。**全部を覚える必要はありません。** 分からなくなったときに、この表に戻ってきてください。

| 書き方 | 意味 | 詳しくは |
| :--- | :--- | :--- |
| `def 名前(引数):` | 関数を作る。引数を受け取って結果を返す処理に、名前を付ける | 第 4 章 |
| `return 値` | 関数の結果を返す | 第 4 章 |
| `output: int` | 引数 `output` は整数（`int`）を渡す、という**型ヒント**。Python は実行するときにはチェックしない | 第 2 章 |
| `-> float` / `-> None` | 関数が返す値の型ヒント。`float` は小数。テストの関数には `-> None` を付ける | 第 2 章 |
| `a / b` | 割り算。結果は、割り切れても小数（`float`）になる | 第 2 章 |
| `if 条件:` | 条件が成り立つときだけ、字下げした中の処理を実行する | 第 5 章 |
| `raise ValueError(...)` | 「この入力は、おかしい」と、エラーを起こして知らせる | 第 6 章 |
| `from ... import ...` | 他のファイルで作った関数などを読み込む | 第 6 章 |

テストのコードには、次の書き方が出てきます。

| 書き方 | 意味 |
| :--- | :--- |
| `def test_名前() -> None:` | テストを 1 つ作る。pytest は、`test_` で始まる名前の関数を実行する。名前は日本語でよい。「何を確かめるか」を文章で書く |
| `assert 式` | 式が成り立つ（`True` になる）ことを確かめる。成り立たなければ、テストは失敗する |
| `==` | 左と右が等しいかを調べる（`=` は、値を名前に結び付ける別の意味） |
| `with pytest.raises(ValueError, match="…"):` | 中の処理で `ValueError` が起き、その説明文に「…」が含まれることを確かめる |

### Red: 最初のテストを書く

最初に、実装がまだない関数のテストを書きます。

1. 章のディレクトリを作ります。

    ```bash
    mkdir practice/chapter01
    ```

2. `practice/chapter01/test_productivity.py` を作って、次の内容を書きます。ファイル名は `test_` で始めます。期待する値は、紙で計算して書きます。

    <!-- replay: set practice/chapter01/test_productivity.py -->
    ```python
    from practice.chapter01.productivity import productivity


    def test_生産性は産出量を投入量で割った値() -> None:
        assert productivity(output=200, inputs=4) == 50
    ```

3. テストを実行します。

    ```bash
    uv run pytest practice/chapter01
    ```

関数がないので、失敗します。**失敗を確かめることが大切です。**

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter01.productivity'
```

### Green: 最小の実装で通す

テストを通す最小の実装は、式をそのまま書くことです。`practice/chapter01/productivity.py` を作って、次の内容を書きます。

<!-- replay: set practice/chapter01/productivity.py -->
```python
def productivity(output: int, inputs: int) -> float:
    return output / inputs
```

もう一度、`uv run pytest practice/chapter01` を実行します。

<!-- replay: run -->
```text
1 passed
```

`200 / 4` の結果は、整数の `50` ではなく小数の `50.0` です。それでも `50.0 == 50` は成り立つので、テストは通ります（整数と小数の違いは、第 2 章で学びます）。

### 次のテストを足す

割り切れない場合も、確かめます。テストのファイルの末尾に、書き足します。

<!-- replay: add practice/chapter01/test_productivity.py -->
```python
def test_割り切れない生産性は小数になる() -> None:
    assert productivity(output=10, inputs=4) == 2.5
```

<!-- replay: run -->
```text
2 passed
```

このテストは、実装を変えなくても通ります。それでも残すのは、「生産性は小数になってよい」という仕様の記録になるからです。もし誰かが、割り算を「小数を切り捨てる割り算」（第 2 章の `//`）に書き換えたら、このテストが失敗して知らせてくれます。

次に、おかしな入力を考えます。投入量が 0 だと、割り算ができません。産出量がマイナスというのも、ありえません。ファイルの先頭を、次のようにします。`import pytest` と `from` の行の間は、1 行空けます（完成形と同じ形です）。

<!-- replay: imports practice/chapter01/test_productivity.py -->
```python
import pytest

from practice.chapter01.productivity import productivity
```

末尾に次のテストを書き足します。

<!-- replay: add practice/chapter01/test_productivity.py -->
```python
def test_投入量は0より大きく産出量は0以上でなければならない() -> None:
    with pytest.raises(ValueError, match="投入量は 0 より大きく"):
        productivity(output=10, inputs=0)
    with pytest.raises(ValueError, match="投入量は 0 より大きく"):
        productivity(output=10, inputs=-1)
    with pytest.raises(ValueError, match="産出量は 0 以上"):
        productivity(output=-1, inputs=4)
```

実行すると、失敗します。投入量が 0 のときは、Python が自分で `ZeroDivisionError`（0 で割った、というエラー）を起こしますが、それは `ValueError` ではないからです。

<!-- replay: run -->
```text
1 failed, 2 passed
```

入力を確かめる 4 行を足します。

<!-- replay: set practice/chapter01/productivity.py -->
```python
def productivity(output: int, inputs: int) -> float:
    if inputs <= 0:
        raise ValueError("投入量は 0 より大きくなければならない")
    if output < 0:
        raise ValueError("産出量は 0 以上でなければならない")
    return output / inputs
```

<!-- replay: run -->
```text
3 passed
```

`<=` は「以下」、`<` は「より小さい」です。投入量は 0 を許さないので `<=`、産出量は 0 を許すので `<` を使います。

### 歩留りを求める

歩留りの関数 `yield_rate` を作ります。先に、テストを書きます。`import` の行を、次のように書き換えます。

<!-- replay: imports practice/chapter01/test_productivity.py -->
```python
import pytest

from practice.chapter01.productivity import productivity, yield_rate
```

末尾に、次のテストを足します。2 つ目と 3 つ目は、境界（製品と材料が同じ量、1 kg だけ多い）の確かめです。**境界の値は、必ずテストにします。**

<!-- replay: add practice/chapter01/test_productivity.py -->
```python
def test_歩留りは製品の量を投入した材料の量で割った値() -> None:
    assert yield_rate(output=68, material=80) == 0.85


def test_材料がすべて製品になれば歩留りは1() -> None:
    assert yield_rate(output=80, material=80) == 1


def test_製品の量は投入した材料の量を超えられない() -> None:
    with pytest.raises(ValueError, match="材料の量を超えられない"):
        yield_rate(output=81, material=80)
```

実行して、失敗することを確かめます。

<!-- replay: run -->
```text
ImportError: cannot import name 'yield_rate'
```

実装の末尾に足します。割り算と入力の確認は、`productivity` を使います。同じ計算を 2 回書かずに済みます。

<!-- replay: add practice/chapter01/productivity.py -->
```python
def yield_rate(output: int, material: int) -> float:
    if output > material:
        raise ValueError("製品の量は、投入した材料の量を超えられない")
    return productivity(output, material)
```

<!-- replay: run -->
```text
6 passed
```

### 稼働率を求める

稼働率も、同じ形です。`import` の行を書き換えて、テストを足します。

<!-- replay: imports practice/chapter01/test_productivity.py -->
```python
import pytest

from practice.chapter01.productivity import operating_rate, productivity, yield_rate
```

<!-- replay: add practice/chapter01/test_productivity.py -->
```python
def test_稼働率は稼働した時間を利用できる時間で割った値() -> None:
    assert operating_rate(operating=420, available=480) == 0.875


def test_止まらなければ稼働率は1() -> None:
    assert operating_rate(operating=480, available=480) == 1


def test_稼働した時間は利用できる時間を超えられない() -> None:
    with pytest.raises(ValueError, match="利用できる時間を超えられない"):
        operating_rate(operating=481, available=480)
```

失敗を確かめます。

<!-- replay: run -->
```text
ImportError: cannot import name 'operating_rate'
```

実装を足します。

<!-- replay: add practice/chapter01/productivity.py -->
```python
def operating_rate(operating: int, available: int) -> float:
    if operating > available:
        raise ValueError("稼働した時間は、利用できる時間を超えられない")
    return productivity(operating, available)
```

<!-- replay: run -->
```text
9 passed
```

### Refactor: 完成した実装

テストがすべて通ったら、読みやすく整えます。ここでは、それぞれの関数に、何を返すかを説明する文（docstring）を足します。完成した `productivity.py` です。

<!-- replay: set practice/chapter01/productivity.py -->
```python
def productivity(output: int, inputs: int) -> float:
    """生産性 = 産出量 ÷ 投入量 を返す。投入量 1 単位当たりの産出量。"""
    if inputs <= 0:
        raise ValueError("投入量は 0 より大きくなければならない")
    if output < 0:
        raise ValueError("産出量は 0 以上でなければならない")
    return output / inputs


def yield_rate(output: int, material: int) -> float:
    """歩留り = 製品の量 ÷ 投入した主原材料の量 を返す。1 を超えない。"""
    if output > material:
        raise ValueError("製品の量は、投入した材料の量を超えられない")
    return productivity(output, material)


def operating_rate(operating: int, available: int) -> float:
    """稼働率 = 稼働した時間 ÷ 利用できる時間 を返す。1 を超えない。"""
    if operating > available:
        raise ValueError("稼働した時間は、利用できる時間を超えられない")
    return productivity(operating, available)
```

テストを実行して、件数が変わらないことを確かめます。

<!-- replay: run -->
```text
9 passed
```

**テストが通っているから、安心して書き換えられます。**

完成形のテストです。自分で書いたものより、境界のテストが 2 つ多く入っています（産出量が 0、投入量が 1）。`test/chapter01/test_productivity.py` は `lib.` から読み込みます。自分のファイルでは、`lib.` を `practice.` にします。

```python
import pytest

from lib.chapter01.productivity import operating_rate, productivity, yield_rate


def test_生産性は産出量を投入量で割った値() -> None:
    assert productivity(output=200, inputs=4) == 50


def test_割り切れない生産性は小数になる() -> None:
    assert productivity(output=10, inputs=4) == 2.5


def test_産出量が0なら生産性は0() -> None:
    assert productivity(output=0, inputs=4) == 0


def test_投入量は0より大きく産出量は0以上でなければならない() -> None:
    with pytest.raises(ValueError, match="投入量は 0 より大きく"):
        productivity(output=10, inputs=0)
    with pytest.raises(ValueError, match="投入量は 0 より大きく"):
        productivity(output=10, inputs=-1)
    with pytest.raises(ValueError, match="産出量は 0 以上"):
        productivity(output=-1, inputs=4)


def test_投入量が1のときは産出量がそのまま生産性になる() -> None:
    assert productivity(output=7, inputs=1) == 7


def test_歩留りは製品の量を投入した材料の量で割った値() -> None:
    assert yield_rate(output=68, material=80) == 0.85


def test_材料がすべて製品になれば歩留りは1() -> None:
    assert yield_rate(output=80, material=80) == 1


def test_製品の量は投入した材料の量を超えられない() -> None:
    with pytest.raises(ValueError, match="材料の量を超えられない"):
        yield_rate(output=81, material=80)


def test_稼働率は稼働した時間を利用できる時間で割った値() -> None:
    assert operating_rate(operating=420, available=480) == 0.875


def test_止まらなければ稼働率は1() -> None:
    assert operating_rate(operating=480, available=480) == 1


def test_稼働した時間は利用できる時間を超えられない() -> None:
    with pytest.raises(ValueError, match="利用できる時間を超えられない"):
        operating_rate(operating=481, available=480)
```

完成形には、図を描く `plot.py` のテストもあります（図の作り方は第 7 章で学ぶので、ここでは書きません）。章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter01
```

```text
17 passed
```

### 予想の答え合わせ

予想した答えを、プログラムで確かめます。次の内容を `practice/chapter01/answer.py` に保存して、`uv run python -m practice.chapter01.answer` で実行します（自分の実装を使うときは、`lib.` を `practice.` にします）。

```python
from lib.chapter01.productivity import operating_rate, productivity, yield_rate

print(productivity(200, 4))
print(yield_rate(68, 80))
print(operating_rate(480 - 60, 480))
```

```text
50.0
0.85
0.875
```

- 1 つ目の問い: 1 人当たりの生産性は 50 個です（`50.0` は小数で表した 50 です）
- 2 つ目の問い: 歩留りは 0.85、つまり 85% です。残りの 12 kg はロスです
- 3 つ目の問い: 稼働した時間は 480 − 60 = 420 分で、稼働率は 0.875、つまり 87.5% です

### ノートブックで試す

Jupyter Notebook（ブラウザーで、コードを少しずつ実行できる道具）で、数字を動かして確かめます。`apps/operation-management-programming/python/` で、次のコマンドを実行します。

```bash
uv run jupyter lab --notebook-dir notebooks
```

ターミナルに表示される `http://localhost:8888/lab?token=...` の URL をブラウザーで開き（自動で開くこともあります）、`ch01_preparation_and_first_test.ipynb` を開いて、メニューの Run → Run All Cells を実行します。

- 「スライダーで動かす」の製品とロスのつまみを動かすと、図が描き直されます。つまみを離したときに、再計算します
- ロスを 0 にすると、題名の歩留りが 100.0% になります
- スライダーの初期値は、「Parameters」のセルの数字です。範囲の外の値や、刻みに合わない値を書くと、エラーになります

終わるときは、ターミナルで Ctrl + C を押します。スライダーは、このサイトの上では動きません。

## 1.6 規則で言うと

1. **式は関数にする。** 運営管理の式 1 つを、名前の付いた関数 1 つにする
2. **先にテストを書く。** 手で計算できる値を期待値にする
3. **境界を確かめる。** 「超える」か「以上」かは、同じ値のテストで決める
4. **前提をコードにする。** 「歩留りは 1 を超えない」のように、式に書かれていない前提もテストで決める

| 混同しやすい点 | 違い |
| :--- | :--- |
| 生産性と歩留り | 生産性は、何を投入量にしてもよく、1 を超えることがあります。歩留りは、主原材料についての割合で、1 を超えません |
| 歩留りと良品率 | 歩留りは、投入した材料の量に対する製品の量です。良品率（第 17 章）は、作った製品の数に対する良品の数です。分母が違います |
| 稼働率の分母 | 「利用できる時間」に何を含めるか（休憩、計画した停止など）で、稼働率は変わります。比べるときは、分母の決め方をそろえます |

**このモデルが成り立たない場面**: 生産性は、投入量の単位で値が変わります（1 人当たりと、1 時間当たりでは、別の数になります）。単位の違う生産性を、そのまま比べることはできません。また、この章の関数は、合計の量しか扱いません。1 日の中で、どの時間帯に止まったのか、どの工程でロスが出たのかは分かりません（第 9 章の流動数曲線、第 17 章の設備総合効率）。

## 1.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`productivity`、`yield_rate`、`operating_rate` を自分で書いてください。その後、本文と見比べます |
| 生成 | 検査した数のうち、不良品の割合を求める関数 `defect_rate` を、テストから書いてください。不良品の数は、検査した数を超えないことにします |
| 多様 | 作業者 3 人が 8 時間働いて、360 個の製品を作りました。1 人 1 時間当たりの生産性（個）を、手で計算してから確かめてください |
| 交互 | 歩留りが 0.9 の工程で、製品を 90 kg 作るには、材料を何 kg 投入すればよいでしょうか。手で計算してから、`yield_rate` で確かめてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 本文の完成形と見比べます。次の 3 点を確かめてください。

    - 投入量が 0 以下のときと、産出量が負のとき、`ValueError` を出しているか
    - `yield_rate` と `operating_rate` が、`productivity` を使っているか
    - 製品と材料が同じ量のとき、歩留りが 1 になる（エラーにならない）か

    **生成**: テストを先に書きます。

    ```python
    def test_不良率は不良品の数を検査した数で割った値() -> None:
        assert defect_rate(defects=3, inspected=200) == 0.015
        assert defect_rate(defects=0, inspected=200) == 0


    def test_不良品の数は検査した数を超えられない() -> None:
        with pytest.raises(ValueError):
            defect_rate(defects=201, inspected=200)
    ```

    実装の例です。

    ```python
    def defect_rate(defects: int, inspected: int) -> float:
        if defects > inspected:
            raise ValueError("不良品の数は、検査した数を超えられない")
        return productivity(defects, inspected)
    ```

    **多様**: 投入量は 3 人 × 8 時間 = 24 人時（1 人が 1 時間働いた量を 1 とする単位）です。360 ÷ 24 = 15 個です。

    ```python
    def test_多様の解答() -> None:
        assert productivity(360, 3 * 8) == 15
    ```

    **交互**: 材料 × 0.9 = 90 kg なので、材料は 90 ÷ 0.9 = 100 kg です。

    ```python
    def test_交互の解答() -> None:
        assert yield_rate(90, 100) == 0.9
    ```

## 1.8 振り返り

次の 3 つを、短くノートに書いてください。

- 予想した値と、結果は一致しましたか。違っていたら、何が原因でしたか
- 詰まった所はどこでしたか
- 身の回りの「投入と産出」（料理、勉強、通勤など）で、試してみたい数字は何ですか

## 1.9 まとめ

- 生産性・歩留り・稼働率を、`productivity`、`yield_rate`、`operating_rate` の 3 つの関数にした
- テストを先に書いて失敗を確かめ、最小の実装で通し、整える手順（Red → Green → Refactor）を体験した
- 境界の値（材料と同じ量、1 だけ多い量）は、テストで決める

第 2 章では、型と変数を学び、小売業の値入率（売価基準と原価基準）を計算します。
