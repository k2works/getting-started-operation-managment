---
type: Article
title: "第 3 章: リストと辞書、JAN コード"
description: "JAN コードのチェックデジットの計算と、コードの分類を関数にしながら、リスト・辞書・文字列の扱いを学ぶ。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-02T00:00:00Z }
---

# 第 3 章: リストと辞書、JAN コード

## 3.1 この章の地図

この章では、商品のバーコードの番号である **JAN コード** の、最後の 1 桁（**チェックデジット**）を計算する関数を作ります。チェックデジットは、読み取りや打ち込みの間違いを見つけるための数字です。あわせて、コードの先頭の数字から、どんな種類のコードかを分類します。

道具は、Python の **文字列**、**リスト**、**辞書** です。この章は、図を描きません。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | JAN コードの構成、チェックデジット（モジュラス 10、ウェイト 3・1）、ソースマーキングとインストアマーキング |
| 新しく使う Python | リストと辞書、文字列（添字とスライス） |
| あわせて出てくる | `len`、`in`、`sum`、`int`、リスト内包表記、`str.isdigit`・`str.isascii` |
| ファイル | 実装: `lib/chapter03/jan.py`／テスト: `test/chapter03/test_jan.py`（自分で書くときは `practice/chapter03/`） |
| 前提 | [第 2 章](02-data-types-and-markup.md) の、型と `//`・`%` |

### 式とコードの対応

| 運営管理の言葉 | コードの名前 |
| :--- | :--- |
| チェックデジットを除いた数字の並び | `body`（文字列） |
| チェックデジット | `jan_check_digit` の戻り値 |
| チェックデジットが合っているか | `is_valid_jan` |
| マーキングの種類と、事業者の国 | `classify_jan` の戻り値（辞書） |

## 3.2 予想する

紙で答えてから、先へ進みます。3.3 の計算の手順を読んでから答えてもかまいません。

1. `451234567890` の 12 桁に付けるチェックデジットは、いくつですか
2. 正しいコード `4512345678906` の、10・11 桁目の `8` と `9` を入れ替えた `4512345679806` は、正しいコードと判定されるでしょうか
3. Python で `"45" + "6"` と `45 + 6` を計算すると、それぞれ何になるでしょうか

## 3.3 JAN コードの考え方

### JAN コードの構成

**JAN コード** は、商品を識別する番号で、世界共通の商品コード **GTIN** の、日本での呼び方です。番号は、GS1 Japan（一般財団法人 流通システム開発センター）が、事業者に貸与します。

| タイプ | 桁数 | 構成 |
| :--- | :--- | :--- |
| 標準タイプ（GTIN-13） | 13 桁 | GS1 事業者コード（9・10・7 桁）＋ 商品アイテムコード（3・2・5 桁）＋ チェックデジット（1 桁） |
| 短縮タイプ（GTIN-8） | 8 桁 | 小さな商品に使う。GTIN-8 ワンオフキーと、短縮タイプの GS1 事業者コード（6 桁）で設定するものがある |

GS1 Japan は、**45 か 49 で始まる** 事業者コードを貸与しています。先頭の 2 桁で、どの国の GS1 の機関が貸与した番号かが分かります。構成と 45・49 は、2026-12-02 に [GS1 Japan の JAN コードの説明](https://www.gs1jp.org/code/jan/about_jan.html) で確認しました。

### チェックデジットの計算（モジュラス 10、ウェイト 3・1）

チェックデジットを除いた数字に、**右端から順に 3、1、3、1、…** の重み（ウェイト）を掛けて足し、その和を 10 の倍数に切り上げるのに足りない数が、チェックデジットです。`451234567890` の場合は、次のとおりです。

| 桁（左から） | 4 | 5 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 0 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ウェイト | 1 | 3 | 1 | 3 | 1 | 3 | 1 | 3 | 1 | 3 | 1 | 3 |

1. ウェイト 3 の桁の和: 5 + 2 + 4 + 6 + 8 + 0 = 25。3 倍して 75
2. ウェイト 1 の桁の和: 4 + 1 + 3 + 5 + 7 + 9 = 29
3. 合計: 75 + 29 = 104
4. 104 を 10 の倍数に切り上げると 110。足りない数 6 が、チェックデジット

和がちょうど 10 の倍数のときは、チェックデジットは 0 です。短縮タイプも、7 桁に同じ計算をします。読み取った側は、同じ計算をして、最後の桁と合うかを確かめます。1 桁の間違いは必ず見つかり、隣り合う 2 桁の入れ替えも、多くの場合に見つかります。

### ソースマーキングとインストアマーキング

| 種類 | 誰が付けるか | 例 |
| :--- | :--- | :--- |
| ソースマーキング | メーカーなどが、製造や出荷の段階で、商品の包装に印刷する | 加工食品、日用品 |
| インストアマーキング | 店が、店の中だけで使う番号を、ラベルにして貼る | 量り売りの総菜、精肉 |

インストアマーキングには、02 と 20〜29 で始まる番号を使います。GS1 の仕様で、店の中など限られた範囲で使う番号として取ってあるものです（GS1 Japan のインストアマーキングの説明のページは、確認した日には開けませんでした。実務では、最新の資料で確かめてください）。インストアマーキングには、次の 2 つの使い方があります。この章では、区別まではしません。

- **PLU**（Price Look Up）: コードは商品だけを表し、売価は、レジがコンピューターの商品の表から引く
- **NonPLU**: 売価そのものを、コードの中に入れる。重さで売価が変わる生鮮食品などに使う

物流の箱に付ける **ITF**（14 桁）、賞味期限やロット番号も入れられる **GS1-128**、小さな面積に多くの情報を入れられる **二次元コード** もあります。どれも GTIN を中心にした仕組みです。

## 3.4 プログラミング

### 文字列

JAN コードは、数字だけでできていますが、**文字列**（`str`）として扱います。先頭の 0 を落とさないため（`0212345678909` を整数にすると、`212345678909` になります）と、1 桁ずつ取り出すためです。

```text
>>> code = "4512345678906"
>>> len(code)
13
>>> code[0]
'4'
>>> code[-1]
'6'
>>> code[:2]
'45'
>>> code[:-1]
'451234567890'
>>> "45" + "6"
'456'
>>> int(code[-1]) + 1
7
```

- `len` は、文字の数を返します
- `code[0]` は、先頭（0 番目）の文字です。番号（**添字**）は 0 から数えます。`-1` は、末尾の文字です
- `code[:2]` は、先頭から 2 文字、`code[:-1]` は末尾の 1 文字を除いた残りです。`[始まり:終わり]` の形で一部を取り出すことを、**スライス** といいます。終わりの位置の文字は含みません
- 文字列どうしの `+` は、つなぎます。数として計算するときは、`int` で整数にします

### リスト

**リスト** は、値を順に並べたものです。`[ ]` で囲んで、`,` で区切ります。

```text
>>> digits = [4, 5, 1, 2]
>>> digits[-1]
2
>>> sum(digits)
12
>>> digits[-1::-2]
[2, 5]
>>> [int(char) for char in "4512"]
[4, 5, 1, 2]
>>> 7 in [7, 12]
True
```

- スライスの 3 つ目の数は、**刻み** です。`[-1::-2]` は、末尾から 1 つおきに逆向きに取り出します。`[-2::-2]` は、末尾の 1 つ手前から 1 つおきです。これで、ウェイト 3 の桁と 1 の桁を、分けて取り出せます
- `sum` は、リストの和を返します
- `[int(char) for char in "4512"]` は、文字列の 1 文字ずつを `int` にした、新しいリストを作ります（**リスト内包表記**）
- `in` は、リストにその値が入っているかを、`bool` で返します

### Red と Green: チェックデジット

`practice/chapter03/` を作り（`mkdir practice/chapter03`）、`practice/chapter03/test_jan.py` にテストを書きます。期待する値は、3.3 の手順で手計算します。

<!-- replay: imports practice/chapter03/test_jan.py -->
```python
from practice.chapter03.jan import jan_check_digit
```

<!-- replay: add practice/chapter03/test_jan.py -->
```python
def test_チェックデジットは右から交互に3と1を掛けた和で決まる() -> None:
    assert jan_check_digit("451234567890") == 6


def test_和が10の倍数ならチェックデジットは0() -> None:
    assert jan_check_digit("4512345") == 0


def test_短縮タイプの7桁からもチェックデジットを求める() -> None:
    assert jan_check_digit("4996871") == 2
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter03.jan'
```

`practice/chapter03/jan.py` に、手順をそのまま書きます。

<!-- replay: set practice/chapter03/jan.py -->
```python
def jan_check_digit(body: str) -> int:
    digits = [int(char) for char in body]
    total = sum(digits[-1::-2]) * 3 + sum(digits[-2::-2])
    return (10 - total % 10) % 10
```

- `total % 10` は、和を 10 で割った余りです。104 なら 4 です
- `10 - 4` は 6 です。余りが 0 のときは `10 - 0` が 10 になるので、もう一度 `% 10` をして 0 にします

<!-- replay: run -->
```text
3 passed
```

### おかしな入力を断る

桁の数が違う文字列や、数字でない文字が入った文字列からは、チェックデジットを求められません。`import pytest` を足して、テストを書きます。

<!-- replay: imports practice/chapter03/test_jan.py -->
```python
import pytest

from practice.chapter03.jan import jan_check_digit
```

<!-- replay: add practice/chapter03/test_jan.py -->
```python
@pytest.mark.parametrize(
    "body",
    ["45123456789", "4512345678901", "45123456789a", "４５１２３４５６７８９０", ""],
)
def test_12桁か7桁の半角数字でなければ受け付けない(body: str) -> None:
    with pytest.raises(ValueError, match="12 桁か 7 桁"):
        jan_check_digit(body)
```

<!-- replay: run -->
```text
5 failed, 3 passed
```

5 件とも失敗します。桁の数が違っても、計算はできてしまうからです。`"a"` は `int` でエラーになりますが、`ValueError` の文が違います。4 つ目の **全角の数字** は、`int("４")` が `4` を返すので、計算できてしまいます。

文字列には、中身を調べるメソッド（値に付いた関数）があります。

```text
>>> "4512".isdigit()
True
>>> "４５１２".isdigit()
True
>>> "４５１２".isascii()
False
```

`isdigit` は、全角の数字も数字とみなします。そこで、`isascii`（半角の英数字や記号だけか）と組み合わせます。2 つの関数を、次のようにします。

<!-- replay: set practice/chapter03/jan.py -->
```python
def _is_digits(text: str) -> bool:
    """半角の数字だけでできているか。全角の数字は、isdigit だけでは通ってしまう。"""
    return text.isascii() and text.isdigit()


def jan_check_digit(body: str) -> int:
    """チェックデジットを除いた数字（標準タイプは 12 桁、短縮タイプは 7 桁）から、
    チェックデジットを返す（モジュラス 10、ウェイト 3・1）。"""
    if len(body) not in [7, 12] or not _is_digits(body):
        raise ValueError("12 桁か 7 桁の半角数字で指定する")
    digits = [int(char) for char in body]
    total = sum(digits[-1::-2]) * 3 + sum(digits[-2::-2])
    return (10 - total % 10) % 10
```

- `not in` は、「入っていない」です
- `or` は、どちらかが `True` なら `True`、`and` は、両方が `True` のときだけ `True` です
- 名前が `_` で始まる関数は、このファイルの中だけで使う、という約束です

<!-- replay: run -->
```text
8 passed
```

### 正しいコードか確かめる

読み取ったコードが正しいかは、最後の 1 桁を除いて計算し、最後の桁と比べれば分かります。`import` を書き換えて、テストを足します。

<!-- replay: imports practice/chapter03/test_jan.py -->
```python
import pytest

from practice.chapter03.jan import is_valid_jan, jan_check_digit
```

<!-- replay: add practice/chapter03/test_jan.py -->
```python
@pytest.mark.parametrize("code", ["4512345678906", "49968712", "2000000123455"])
def test_チェックデジットが合えば正しいコード(code: str) -> None:
    assert is_valid_jan(code)


@pytest.mark.parametrize(
    "code",
    [
        "4512345678916",
        "4512345679806",
        "49968713",
        "451234567890",
        "45123456789066",
        "451234567890a",
        "４５１２３４５６７８９０６",
    ],
)
def test_打ち間違いや形の違うコードは正しくない(code: str) -> None:
    assert not is_valid_jan(code)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'is_valid_jan'
```

<!-- replay: add practice/chapter03/jan.py -->
```python
def is_valid_jan(code: str) -> bool:
    """13 桁か 8 桁の JAN コードの、チェックデジットが合っているか。"""
    if len(code) not in [8, 13] or not _is_digits(code):
        return False
    return jan_check_digit(code[:-1]) == int(code[-1])
```

形が違うコードは、チェックデジットを計算する前に `False` を返します。`return` は、そこで関数を終えます。

<!-- replay: run -->
```text
18 passed
```

### 辞書でコードを分類する

**辞書** は、**キー** と **値** の組を集めたものです。`{キー: 値, ...}` と書き、キーで値を引きます。

```text
>>> prefixes = {"45": "日本", "49": "日本"}
>>> prefixes["49"]
'日本'
>>> prefixes.get("50", "日本以外")
'日本以外'
>>> "45" in prefixes
True
```

- `prefixes["49"]` のように、`[ ]` にキーを書くと、値が返ります。ないキーを書くと、`KeyError` になります
- `get` は、キーがないときに、2 つ目の引数の値を返します
- 辞書に対する `in` は、キーがあるかを調べます

分類の結果も、辞書で返すことにします。`"marking"`（マーキングの種類）と `"country"`（事業者の国）の 2 つのキーを持たせます。`import` を書き換えて、テストを足します。

<!-- replay: imports practice/chapter03/test_jan.py -->
```python
import pytest

from practice.chapter03.jan import classify_jan, is_valid_jan, jan_check_digit
```

<!-- replay: add practice/chapter03/test_jan.py -->
```python
def test_日本の事業者のコード() -> None:
    assert classify_jan("4512345678906") == {"marking": "ソース", "country": "日本"}


def test_45と49のほかは日本以外() -> None:
    assert classify_jan("5012345678900") == {"marking": "ソース", "country": "日本以外"}
    assert classify_jan("0112345678902") == {"marking": "ソース", "country": "日本以外"}


@pytest.mark.parametrize("code", ["0212345678909", "2000000123455", "2912345678906"])
def test_02と20から29はインストアマーキング(code: str) -> None:
    assert classify_jan(code) == {"marking": "インストア", "country": "なし"}


@pytest.mark.parametrize("code", ["1912345678907", "3012345678902"])
def test_インストアの範囲の外はソースマーキング(code: str) -> None:
    assert classify_jan(code)["marking"] == "ソース"


@pytest.mark.parametrize("code", ["4512345678916", "49968712"])
def test_分類できるのは正しい標準タイプだけ(code: str) -> None:
    with pytest.raises(ValueError, match="正しい 13 桁"):
        classify_jan(code)
```

範囲の境目（19 と 20、29 と 30）を、両側から確かめています。実装では、45・49 を辞書に、インストアマーキングの先頭の 2 桁をリストにします。ファイルの先頭に、次の 2 行を足します。全部大文字の名前は、書き換えない値（定数）だという約束です。

<!-- replay: imports practice/chapter03/jan.py -->
```python
JAPAN_PREFIXES = {"45": "日本", "49": "日本"}
IN_STORE_PREFIXES = ["02", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29"]
```

末尾に、関数を足します。

<!-- replay: add practice/chapter03/jan.py -->
```python
def classify_jan(code: str) -> dict[str, str]:
    """標準タイプ（13 桁）のコードを、マーキングの種類と事業者の国に分類する。"""
    if len(code) != 13 or not is_valid_jan(code):
        raise ValueError("正しい 13 桁の JAN コードで指定する")
    prefix = code[:2]
    if prefix in IN_STORE_PREFIXES:
        return {"marking": "インストア", "country": "なし"}
    return {"marking": "ソース", "country": JAPAN_PREFIXES.get(prefix, "日本以外")}
```

- 戻り値の型 `dict[str, str]` は、「キーも値も文字列の辞書」です
- インストアマーキングの番号は、店の中だけで使うので、事業者の国はありません
- 短縮タイプの先頭の数字の意味は、標準タイプと違うので、分類の対象にしません

<!-- replay: run -->
```text
27 passed
```

### Refactor

関数の名前と docstring で、何をするかが読めるようになっています。完成形は `lib/chapter03/jan.py` で、ファイルの先頭に、このファイルの説明（docstring）が 1 行あります。完成形のテストは、自分で書いたもの 27 件に、正しくないときに `False` そのものを返すことを確かめる 1 件を足した 28 件です。

```bash
uv run pytest test/chapter03
```

```text
28 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter03/answer.py` に保存して、`uv run python -m practice.chapter03.answer` で実行します。

```python
from lib.chapter03.jan import is_valid_jan, jan_check_digit

print(jan_check_digit("451234567890"))
print(is_valid_jan("4512345679806"))
print("45" + "6", 45 + 6)
```

```text
6
False
456 51
```

- 1 つ目の問い: 3.3 の表のとおり、6 です
- 2 つ目の問い: 正しくないと判定されます。8 と 9 はウェイトの違う位置にあるので、入れ替えると和が (9 − 8) × (3 − 1) = 2 だけ変わり、チェックデジットが合わなくなります
- 3 つ目の問い: 文字列どうしの `+` はつなぐので `"456"`、整数どうしは足すので `51` です

### ノートブックで試す

`notebooks/ch03_containers_and_jan_code.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。この章のノートブックには、スライダーはありません。「Parameters」のセルのコードを書き換えて、もう一度、上から実行します。1 桁ずつ打ち間違えたコードを作って、いくつ見破れるかを数えるセルもあります（`for` は第 5 章で学びます）。

## 3.5 規則で言うと

1. **番号は文字列で持つ。** 先頭の 0 が意味を持つ値を、整数にしない
2. **入力の形を先に確かめる。** 桁の数と、半角の数字かどうかを、計算の前に調べる
3. **表で引ける対応は、辞書にする。** `if` を並べる代わりに、キーで値を引く

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| ソースマーキングとインストアマーキング | 先頭の 2 桁が `IN_STORE_PREFIXES` に入っているかの違いです |
| PLU と NonPLU | PLU はコードで売価を引き、NonPLU はコードの中に売価を持ちます。この章の関数は、区別しません |
| 標準タイプと短縮タイプ | チェックデジットの計算は同じで、`body` の桁の数（12 か 7）が違います |
| `isdigit` と、`isascii` を組み合わせた判定 | `isdigit` だけでは、全角の数字を通してしまいます |
| `code[-1]` と `code[:-1]` | 前は末尾の 1 文字、後は末尾の 1 文字を除いた残りです |

**このモデルが成り立たない場面**: チェックデジットが合っていても、その番号の商品が実在するとは限りません。番号が正しい形かどうかと、商品の登録があるかどうかは、別に確かめます。また、2 桁以上の間違いが重なると、偶然チェックデジットが合ってしまうことがあります。

## 3.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、チェックデジットの計算の 4 つの手順を、紙に書いてください |
| 生成 | 12 桁の数字に、チェックデジットを付けた 13 桁のコードを返す関数 `with_check_digit(body)` を、テストから書いてください |
| 多様 | `490000012345` のチェックデジットを、手で計算してから確かめてください |
| 交互 | 第 2 章の復習です。インストアマーキングで売る総菜の原価が 280 円です。売価値入率 30% の売価（1 円未満は切り上げ）はいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 3.3 の 1〜4 の手順と見比べます。ウェイト 3 を、右端（チェックデジットの左隣）の桁から付けることを確かめてください。

    **生成**: テストと実装の例です。

    ```python
    def with_check_digit(body: str) -> str:
        return body + str(jan_check_digit(body))


    def test_チェックデジットを付けたコードは正しい() -> None:
        assert with_check_digit("451234567890") == "4512345678906"
        assert is_valid_jan(with_check_digit("490000012345"))
    ```

    **多様**: ウェイト 3 の桁は 5、3、1、0、0、9 で、和は 18、3 倍して 54 です。ウェイト 1 の桁は 4、2、0、0、0、4 で、和は 10 です。合計 64 なので、チェックデジットは 6 です。

    ```python
    def test_多様の解答() -> None:
        assert jan_check_digit("490000012345") == 6
    ```

    **交互**: 280 × 100 ÷ 70 = 400 円です。割り切れるので、切り上げは起きません。

    ```python
    def test_交互の解答() -> None:
        assert price_from_cost(280, 30) == 400
    ```

## 3.7 振り返り

- 予想は当たりましたか。2 つ目の問いで、入れ替えても見破れない数字の組（差が 5 の組）を、1 つ探してください
- 番号を整数ではなく文字列で持つ理由を、自分の言葉で書いてください

## 3.8 まとめ

- JAN コードのチェックデジットを、文字列のスライスとリストで計算した
- 入力の形（桁の数、半角の数字）を、計算の前に確かめた
- 先頭の 2 桁と意味の対応を、辞書とリストで表した

[第 4 章](04-functions-and-standard-time.md) では、関数の引数の既定値を使って、作業の標準時間を計算します。
