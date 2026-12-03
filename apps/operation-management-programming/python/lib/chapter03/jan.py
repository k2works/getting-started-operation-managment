"""JAN コード（GTIN-13 と GTIN-8）のチェックデジットと分類。"""

JAPAN_PREFIXES = {"45": "日本", "49": "日本"}
IN_STORE_PREFIXES = ["02", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29"]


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


def is_valid_jan(code: str) -> bool:
    """13 桁か 8 桁の JAN コードの、チェックデジットが合っているか。"""
    if len(code) not in [8, 13] or not _is_digits(code):
        return False
    return jan_check_digit(code[:-1]) == int(code[-1])


def classify_jan(code: str) -> dict[str, str]:
    """標準タイプ（13 桁）のコードを、マーキングの種類と事業者の国に分類する。"""
    if len(code) != 13 or not is_valid_jan(code):
        raise ValueError("正しい 13 桁の JAN コードで指定する")
    prefix = code[:2]
    if prefix in IN_STORE_PREFIXES:
        return {"marking": "インストア", "country": "なし"}
    return {"marking": "ソース", "country": JAPAN_PREFIXES.get(prefix, "日本以外")}
