#!/usr/bin/env python3
"""将测试用例 JSON 导出为带样式的 Excel (.xlsx)。

用法:
    python3 build_xlsx.py --input cases.json --output /path/to/测试用例.xlsx

输入 JSON 结构:
    {
      "title": "拍立得迭代测试用例",        # 可选，作为 sheet 名
      "cases": [
        {
          "功能模块": "...",
          "测试层级 (整体/局部)": "整体",
          "用例类型 (正向/逆向)": "正向",
          "测试标题": "...",
          "前置条件": "...",
          "测试步骤": "1. ...<br>2. ...",
          "预期结果": "1. ...<br>2. ...",
          "实际结果": ""
        }
      ]
    }
也可直接传入用例数组（不带外层对象）。

步骤/预期结果中的 <br> 会被转换为单元格内真实换行。实际结果列强制留空。
"""
import argparse
import json
import os
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HEADERS = [
    "功能模块",
    "测试层级 (整体/局部)",
    "用例类型 (正向/逆向)",
    "测试标题",
    "前置条件",
    "测试步骤",
    "预期结果",
    "实际结果",
]

COL_WIDTHS = [16, 16, 16, 34, 30, 52, 52, 16]


def to_cell_text(value):
    if value is None:
        return ""
    text = value if isinstance(value, str) else str(value)
    # 统一各种换行写法为真实换行
    text = re.sub(r"<\s*br\s*/?\s*>", "\n", text, flags=re.IGNORECASE)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        payload = json.load(f)

    cases = payload if isinstance(payload, list) else payload.get("cases", [])
    if not cases:
        raise SystemExit("输入 JSON 中没有用例 (cases 为空)。")
    title = "测试用例" if isinstance(payload, list) else (payload.get("title") or "测试用例")

    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]  # Excel sheet 名上限 31 字符

    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Arial", size=10)
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    body_align = Alignment(horizontal="left", vertical="top", wrap_text=True)

    ws.append(HEADERS)
    for col, _ in enumerate(HEADERS, start=1):
        c = ws.cell(row=1, column=col)
        c.fill = header_fill
        c.font = header_font
        c.alignment = header_align
        c.border = border

    for row in cases:
        values = []
        for h in HEADERS:
            values.append("" if h == "实际结果" else to_cell_text(row.get(h, "")))
        ws.append(values)

    for r in range(2, ws.max_row + 1):
        for col in range(1, len(HEADERS) + 1):
            c = ws.cell(row=r, column=col)
            c.font = body_font
            c.alignment = body_align
            c.border = border

    for col, width in enumerate(COL_WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(col)].width = width

    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 28

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    wb.save(args.output)
    print(f"已导出 {len(cases)} 条用例 -> {args.output}")


if __name__ == "__main__":
    main()
