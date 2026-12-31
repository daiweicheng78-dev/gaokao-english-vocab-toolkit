#!/usr/bin/env python3
"""Validate, search, and summarize a Gaokao English vocabulary CSV.

The toolkit intentionally ships without any textbook or full vocabulary
dataset. Point it at a CSV file that you created or are otherwise entitled
to use.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable

EXPECTED_FIELDS = [
    "序号",
    "印刷页码",
    "PDF页码",
    "栏位",
    "字母/模块",
    "所属主词条",
    "元素类型",
    "细分类",
    "义项编号",
    "英文内容",
    "音标",
    "词性",
    "中文释义/翻译",
    "补充标注/原文备注",
    "是否上海新增200词",
    "检索词干(辅助索引)",
]

NUMERIC_FIELDS = ("序号", "印刷页码", "PDF页码")
YES_NO_VALUES = {"", "是", "否"}


class VocabError(ValueError):
    """Raised when a vocabulary file cannot be read as expected."""


def read_rows(path: str | Path) -> tuple[list[str], list[dict[str, str]]]:
    """Read a UTF-8 CSV file and return its header and normalized rows."""
    csv_path = Path(path)
    try:
        with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise VocabError("CSV 文件缺少表头")
            fields = [field.strip() for field in reader.fieldnames]
            rows: list[dict[str, str]] = []
            for raw_row in reader:
                if None in raw_row:
                    line_number = reader.line_num
                    raise VocabError(f"第 {line_number} 行的列数多于表头")
                row = {
                    field: (raw_row.get(field) or "").strip()
                    for field in fields
                }
                if any(row.values()):
                    rows.append(row)
    except FileNotFoundError as exc:
        raise VocabError(f"找不到文件：{csv_path}") from exc
    except UnicodeDecodeError as exc:
        raise VocabError("文件不是有效的 UTF-8 文本") from exc
    return fields, rows


def validate_rows(
    fields: list[str], rows: Iterable[dict[str, str]]
) -> dict[str, object]:
    """Validate rows against the documented 16-field schema."""
    errors: list[str] = []
    warnings: list[str] = []
    row_list = list(rows)

    if fields != EXPECTED_FIELDS:
        missing = [field for field in EXPECTED_FIELDS if field not in fields]
        extra = [field for field in fields if field not in EXPECTED_FIELDS]
        if missing:
            errors.append(f"缺少字段：{', '.join(missing)}")
        if extra:
            errors.append(f"存在未定义字段：{', '.join(extra)}")
        if not missing and not extra:
            errors.append("字段齐全，但顺序与 docs/schema.md 不一致")

    seen_ids: dict[str, int] = {}
    for index, row in enumerate(row_list, start=2):
        for field in NUMERIC_FIELDS:
            value = row.get(field, "")
            if value and not value.isdigit():
                errors.append(f"第 {index} 行：{field} 应为非负整数，实际为 {value!r}")

        row_id = row.get("序号", "")
        if row_id:
            if row_id in seen_ids:
                errors.append(
                    f"第 {index} 行：序号 {row_id} 与第 {seen_ids[row_id]} 行重复"
                )
            else:
                seen_ids[row_id] = index
        else:
            warnings.append(f"第 {index} 行：序号为空")

        if not row.get("英文内容"):
            errors.append(f"第 {index} 行：英文内容为空")
        if not row.get("所属主词条"):
            warnings.append(f"第 {index} 行：所属主词条为空")
        if row.get("是否上海新增200词", "") not in YES_NO_VALUES:
            errors.append(
                f"第 {index} 行：是否上海新增200词只能是“是”“否”或空"
            )

    return {
        "ok": not errors,
        "rows": len(row_list),
        "fields": len(fields),
        "unique_headwords": len(
            {row.get("所属主词条", "") for row in row_list if row.get("所属主词条")}
        ),
        "errors": errors,
        "warnings": warnings,
    }


def summarize(rows: Iterable[dict[str, str]]) -> dict[str, object]:
    row_list = list(rows)
    return {
        "rows": len(row_list),
        "unique_headwords": len(
            {row.get("所属主词条", "") for row in row_list if row.get("所属主词条")}
        ),
        "by_module": dict(sorted(Counter(row.get("字母/模块", "") for row in row_list).items())),
        "by_element_type": dict(
            sorted(Counter(row.get("元素类型", "") for row in row_list).items())
        ),
        "shanghai_additional_200": dict(
            sorted(Counter(row.get("是否上海新增200词", "") for row in row_list).items())
        ),
    }


def search_rows(
    rows: Iterable[dict[str, str]], query: str, field: str | None, limit: int
) -> list[dict[str, str]]:
    needle = query.casefold()
    matches: list[dict[str, str]] = []
    for row in rows:
        values = [row.get(field, "")] if field else row.values()
        if any(needle in value.casefold() for value in values):
            matches.append(row)
            if len(matches) >= limit:
                break
    return matches


def print_json(value: object) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="校验、检索和统计高考英语词汇 CSV（不内置任何教材词表）"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="按 16 字段结构校验 CSV")
    validate.add_argument("path", help="CSV 文件路径")
    validate.add_argument("--strict", action="store_true", help="警告也视为失败")

    stats = subparsers.add_parser("stats", help="输出词条数量和分类统计")
    stats.add_argument("path", help="CSV 文件路径")

    search = subparsers.add_parser("search", help="按关键词检索")
    search.add_argument("path", help="CSV 文件路径")
    search.add_argument("query", help="要查找的英文或中文关键词")
    search.add_argument(
        "--field",
        choices=EXPECTED_FIELDS,
        help="只检索指定字段；默认检索全部字段",
    )
    search.add_argument("--limit", type=int, default=20, help="最多返回条数（默认 20）")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        fields, rows = read_rows(args.path)
        if args.command == "validate":
            result = validate_rows(fields, rows)
            print_json(result)
            if not result["ok"]:
                return 1
            if args.strict and result["warnings"]:
                return 1
            return 0
        if args.command == "stats":
            print_json(summarize(rows))
            return 0
        if args.command == "search":
            if args.limit < 1:
                raise VocabError("--limit 必须大于 0")
            print_json(search_rows(rows, args.query, args.field, args.limit))
            return 0
    except VocabError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
