import tempfile
import unittest
from pathlib import Path

from vocab_toolkit import EXPECTED_FIELDS, read_rows, search_rows, validate_rows


class VocabToolkitTests(unittest.TestCase):
    def test_sample_is_valid(self) -> None:
        sample = Path(__file__).parents[1] / "examples" / "sample_vocab.csv"
        fields, rows = read_rows(sample)
        result = validate_rows(fields, rows)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["rows"], 4)
        self.assertEqual(result["unique_headwords"], 3)

    def test_duplicate_id_is_rejected(self) -> None:
        row = {field: "" for field in EXPECTED_FIELDS}
        row.update({"序号": "1", "所属主词条": "example", "英文内容": "example"})
        result = validate_rows(EXPECTED_FIELDS, [row, dict(row)])
        self.assertFalse(result["ok"])
        self.assertTrue(any("重复" in error for error in result["errors"]))

    def test_search_is_case_insensitive(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.csv"
            path.write_text(
                ",".join(EXPECTED_FIELDS)
                + "\n1,,,,P,practice,单词,主词条,,Practice,,n.,练习,,否,practice\n",
                encoding="utf-8",
            )
            _, rows = read_rows(path)
        matches = search_rows(rows, "PRACTICE", "英文内容", 10)
        self.assertEqual(len(matches), 1)


if __name__ == "__main__":
    unittest.main()
