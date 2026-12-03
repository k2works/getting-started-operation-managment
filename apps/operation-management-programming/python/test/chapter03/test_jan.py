import pytest

from lib.chapter03.jan import classify_jan, is_valid_jan, jan_check_digit


def test_チェックデジットは右から交互に3と1を掛けた和で決まる() -> None:
    assert jan_check_digit("451234567890") == 6


def test_和が10の倍数ならチェックデジットは0() -> None:
    assert jan_check_digit("4512345") == 0


def test_短縮タイプの7桁からもチェックデジットを求める() -> None:
    assert jan_check_digit("4996871") == 2


@pytest.mark.parametrize(
    "body",
    ["45123456789", "4512345678901", "45123456789a", "４５１２３４５６７８９０", ""],
)
def test_12桁か7桁の半角数字でなければ受け付けない(body: str) -> None:
    with pytest.raises(ValueError, match="12 桁か 7 桁"):
        jan_check_digit(body)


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


def test_正しくないときはFalseそのものを返す() -> None:
    assert is_valid_jan("4512345678916") is False
    assert is_valid_jan("451234567890") is False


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
