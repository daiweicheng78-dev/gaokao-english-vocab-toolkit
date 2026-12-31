# Gaokao English Vocab Toolkit

一个零依赖的 Python 小工具，用来校验、检索和统计结构化的高考英语词汇 CSV。

> 本仓库只开源工具、字段结构和自制示例数据，**不包含任何教材 PDF，也不包含任何教材的全量词表**。请使用你自己整理、或你有权使用的数据文件。

## 功能

- 按 16 个字段的结构校验 CSV
- 检查序号重复、页码格式、英文内容缺失等问题
- 按英文、中文或任意指定字段检索
- 按字母/模块、元素类型等维度统计
- 只使用 Python 标准库，无需安装第三方包

## 快速开始

需要 Python 3.10 或更高版本。

先用仓库自带的示例数据试一下：

```bash
python3 vocab_toolkit.py validate examples/sample_vocab.csv
python3 vocab_toolkit.py stats examples/sample_vocab.csv
python3 vocab_toolkit.py search examples/sample_vocab.csv practice
python3 vocab_toolkit.py search examples/sample_vocab.csv 练习 --field 中文释义/翻译
```

处理自己的词表时，把 CSV 放在 `data/` 目录下再运行：

```bash
python3 vocab_toolkit.py validate data/my-vocab.csv
python3 vocab_toolkit.py search data/my-vocab.csv abandon --limit 10
```

`data/` 中除说明文件外的内容默认被 `.gitignore` 忽略，避免把私人数据或无权公开的数据误提交到 Git。

## 数据格式

CSV 必须使用 UTF-8 编码，并包含以下 16 个字段，顺序见 [`docs/schema.md`](docs/schema.md)：

`序号`、`印刷页码`、`PDF页码`、`栏位`、`字母/模块`、`所属主词条`、`元素类型`、`细分类`、`义项编号`、`英文内容`、`音标`、`词性`、`中文释义/翻译`、`补充标注/原文备注`、`是否上海新增200词`、`检索词干(辅助索引)`。

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```

## 许可证

代码、文档和示例数据采用 [MIT License](LICENSE)。

MIT 许可证只覆盖本仓库的内容，不授予任何第三方教材、词表或其他数据的权利。把自己的数据放入 `data/` 后，是否可以公开或再分发，仍取决于你对该数据拥有的权利。
