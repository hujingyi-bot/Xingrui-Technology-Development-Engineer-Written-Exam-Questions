import re
from typing import Any, Dict, List


CUSTOM_PATTERN = "*自定义*"


def normalize_date(value: str) -> str:
    """Convert dates like '2023 年 6 月 2 日' or '2023-6-2' to YYYY-MM-DD."""
    match = re.search(
        r"(\d{4})\s*(?:年|-|/|\.)\s*(\d{1,2})\s*(?:月|-|/|\.)\s*(\d{1,2})\s*日?",
        value,
    )
    if not match:
        return value

    year, month, day = match.groups()
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def compact_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def field_window(text: str, field: str, all_fields: List[str]) -> str:
    """Return text after a field label until the next requested label or end."""
    start = re.search(rf"{re.escape(field)}\s*[:：]", text)
    if not start:
        return ""

    begin = start.end()
    next_positions = []
    for other in all_fields:
        if other == field:
            continue
        found = re.search(rf"{re.escape(other)}\s*[:：]", text[begin:])
        if found:
            next_positions.append(begin + found.start())

    end = min(next_positions) if next_positions else len(text)
    return text[begin:end]


def search_security_code(window: str) -> Any:
    match = re.search(r"\b\d{6}\.(?:SH|SZ|BJ)\b", window, re.IGNORECASE)
    return match.group(0).upper() if match else None


def search_date_range(window: str) -> List[str]:
    date_pattern = (
        r"\d{4}\s*(?:年|-|/|\.)\s*\d{1,2}\s*(?:月|-|/|\.)\s*\d{1,2}\s*日?"
    )
    dates = re.findall(date_pattern, window)
    return [normalize_date(date) for date in dates]


def custom_search(field: str, window: str) -> Any:
    handlers = {
        "标的证券": search_security_code,
        "换股期限": search_date_range,
    }
    handler = handlers.get(field)
    if not handler:
        return None
    return handler(window)


def regex_search(window: str, pattern: str) -> Any:
    matches = re.findall(pattern, window, flags=re.S)
    if not matches:
        return None

    normalized = []
    for item in matches:
        if isinstance(item, tuple):
            normalized.append(next((part for part in item if part), ""))
        else:
            normalized.append(item)

    return normalized[0] if len(normalized) == 1 else normalized


def reg_search(text: str, regex_list: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    normalized_text = compact_text(text)
    results = []

    for regex_config in regex_list:
        fields = list(regex_config.keys())
        item = {}

        for field, pattern in regex_config.items():
            window = field_window(normalized_text, field, fields)
            if pattern == CUSTOM_PATTERN:
                item[field] = custom_search(field, window)
            else:
                item[field] = regex_search(window, pattern)

        results.append(item)

    return results


if __name__ == "__main__":
    text = """
    标的证券：本期发行的证券为可交换为发行人所持中国长江电力股份
    有限公司股票（股票代码：600900.SH，股票简称：长江电力）的可交换公司债
    券。
    换股期限：本期可交换公司债券换股期限自可交换公司债券发行结束
    之日满 12 个月后的第一个交易日起至可交换债券到期日止，即 2023 年 6 月 2
    日至 2027 年 6 月 1 日止。
    """
    regex_list = [{"标的证券": CUSTOM_PATTERN, "换股期限": CUSTOM_PATTERN}]
    print(reg_search(text, regex_list))
