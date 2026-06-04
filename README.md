# 开发工程师测试题编程题

本目录包含两道编程题的实现代码、运行说明和结果文件。

## 题目一：中国货币网债券数据抓取

目标页面：

https://www.chinamoney.com.cn/english/bdInfo/

筛选条件：

- Bond Type: Treasury Bond
- Issue Year: 2023

实现文件：

- `fetch_chinamoney_bonds.py`

输出文件：

- `chinamoney_treasury_bond_2023.csv`

CSV 字段：

- ISIN
- Bond Code
- Issuer
- Bond Type
- Issue Date
- Latest Rating

运行方式：

```bash
python fetch_chinamoney_bonds.py
```

也可以指定输出文件：

```bash
python fetch_chinamoney_bonds.py output.csv
```

实现说明：

- 通过中国货币网英文页面使用的公开接口获取筛选条件。
- 自动查询 `Treasury Bond` 对应的债券类型编码。
- 按 `Issue Year=2023` 分页抓取全部表格数据。
- 将目标字段写入 UTF-8 BOM 编码 CSV，便于 Excel 直接打开。
- 空值统一保存为 `---`。

## 题目二：自定义正则匹配函数

实现文件：

- `reg_search.py`

函数签名：

```python
def reg_search(text, regex_list):
    ...
```

输入参数：

- `text`: 需要匹配的文本内容。
- `regex_list`: 正则表达式配置列表。

输出参数：

- 匹配到的结果列表。

示例：

```python
text = """
标的证券：本期发行的证券为可交换为发行人所持中国长江电力股份
有限公司股票（股票代码：600900.SH，股票简称：长江电力）的可交换公司债
券。
换股期限：本期可交换公司债券换股期限自可交换公司债券发行结束
之日满 12 个月后的第一个交易日起至可交换债券到期日止，即 2023 年 6 月 2
日至 2027 年 6 月 1 日止。
"""

regex_list = [{
    "标的证券": "*自定义*",
    "换股期限": "*自定义*",
}]

print(reg_search(text, regex_list))
```

输出：

```python
[{"标的证券": "600900.SH", "换股期限": ["2023-06-02", "2027-06-01"]}]
```

实现说明：

- 先压缩文本中的换行和多余空白，处理公告文本常见的跨行问题。
- 按字段名截取对应文本片段，避免不同字段互相干扰。
- `*自定义*` 当前支持：
  - `标的证券`: 提取 `600900.SH`、`000001.SZ` 等证券代码格式。
  - `换股期限`: 提取中文日期或常见分隔符日期，并格式化为 `YYYY-MM-DD`。
- 非 `*自定义*` 的配置会作为普通 Python 正则表达式执行。

运行方式：

```bash
python reg_search.py
```
