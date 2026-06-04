import csv
import json
import sys
import time
import urllib.parse
import urllib.request


BASE_URL = "https://www.chinamoney.com.cn"
CONDITION_URL = f"{BASE_URL}/ags/ms/cm-u-bond-md/BondBaseInfoSearchConditionEN"
DATA_URL = f"{BASE_URL}/ags/ms/cm-u-bond-md/BondMarketInfoListEN"
REFERER = f"{BASE_URL}/english/bdInfo/"

TARGET_BOND_TYPE = "Treasury Bond"
TARGET_ISSUE_YEAR = "2023"
PAGE_SIZE = 15
OUTPUT_FILE = "chinamoney_treasury_bond_2023.csv"

CSV_COLUMNS = [
    ("ISIN", "isin"),
    ("Bond Code", "bondCode"),
    ("Issuer", "entyFullName"),
    ("Bond Type", "bondType"),
    ("Issue Date", "issueStartDate"),
    ("Latest Rating", "debtRtng"),
]


def post_json(url, data=None):
    payload = None
    if data is not None:
        payload = urllib.parse.urlencode(data).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "User-Agent": "Mozilla/5.0",
            "Referer": REFERER,
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Accept": "application/json, text/javascript, */*; q=0.01",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read().decode("utf-8")
    return json.loads(body)


def get_treasury_bond_type_code():
    data = post_json(CONDITION_URL)
    for item in data.get("data", {}).get("bondType", []):
        if item.get("bondDisplayType") == TARGET_BOND_TYPE:
            return item["bondTypeCode"]
    raise RuntimeError(f"Could not find bond type code for {TARGET_BOND_TYPE!r}")


def fetch_page(page_no, bond_type_code):
    params = {
        "pageNo": page_no,
        "pageSize": PAGE_SIZE,
        "isin": "",
        "bondCode": "",
        "issueEnty": "",
        "bondType": bond_type_code,
        "couponType": "",
        "issueYear": TARGET_ISSUE_YEAR,
        "rtngShrt": "",
        "bondSpclPrjctVrty": "",
    }
    data = post_json(DATA_URL, params)
    if data.get("head", {}).get("rep_code") != "200":
        raise RuntimeError(f"Request failed: {data}")
    return data["data"]


def normalize(value):
    if value is None or str(value).strip() == "":
        return "---"
    return str(value).strip()


def main():
    output_file = sys.argv[1] if len(sys.argv) > 1 else OUTPUT_FILE
    bond_type_code = get_treasury_bond_type_code()

    first_page = fetch_page(1, bond_type_code)
    page_total = int(first_page.get("pageTotal", 1))
    rows = list(first_page.get("resultList", []))

    for page_no in range(2, page_total + 1):
        time.sleep(0.2)
        page_data = fetch_page(page_no, bond_type_code)
        rows.extend(page_data.get("resultList", []))

    with open(output_file, "w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow([column_name for column_name, _ in CSV_COLUMNS])
        for row in rows:
            writer.writerow([normalize(row.get(field_name)) for _, field_name in CSV_COLUMNS])

    print(f"Saved {len(rows)} rows to {output_file}")


if __name__ == "__main__":
    main()
