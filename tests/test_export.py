import csv

import pytest
from conftest import FakeResultSet

from cassandracsv import CassandraCsv


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def test_single_file_export_with_header(tmp_path):
    result = FakeResultSet(["user_id", "createdAt"], [(1, "ada"), (2, "grace")])

    CassandraCsv.export(result, output_dir=str(tmp_path), filename="users")

    assert read_csv(tmp_path / "users.csv") == [
        ["user_id", "createdAt"],
        ["1", "ada"],
        ["2", "grace"],
    ]


def test_header_uses_exact_column_names(tmp_path):
    result = FakeResultSet(["user_id", "createdAt"], [(1, "x")])

    CassandraCsv.export(result, output_dir=str(tmp_path), filename="out")

    assert read_csv(tmp_path / "out.csv")[0] == ["user_id", "createdAt"]


def test_with_header_false(tmp_path):
    result = FakeResultSet(["a"], [(1,), (2,)])

    CassandraCsv.export(
        result, output_dir=str(tmp_path), filename="out", with_header=False
    )

    assert read_csv(tmp_path / "out.csv") == [["1"], ["2"]]


def test_custom_separator(tmp_path):
    result = FakeResultSet(["a", "b"], [(1, "x")])

    CassandraCsv.export(result, output_dir=str(tmp_path), filename="out", separator=";")

    assert (tmp_path / "out.csv").read_text().splitlines()[0] == "a;b"


def test_split_by_max_rows_per_file(tmp_path):
    rows = [(i, f"name{i}") for i in range(5)]
    result = FakeResultSet(["id", "name"], rows)

    CassandraCsv.export(
        result,
        output_dir=str(tmp_path),
        filename="part",
        max_rows_per_file=2,
    )

    # header counts toward the line limit and is repeated per file:
    # 5 rows + 1 header = 6 lines -> files of 2 lines each, remainder flushed last
    files = sorted(tmp_path.glob("part_*.csv"))
    assert len(files) == 5
    for i, f in enumerate(files):
        expected = [["id", "name"], [str(i), f"name{i}"]]
        assert read_csv(f) == expected, f


def test_split_without_header(tmp_path):
    rows = [(i,) for i in range(3)]
    result = FakeResultSet(["id"], rows)

    CassandraCsv.export(
        result,
        output_dir=str(tmp_path),
        filename="part",
        max_rows_per_file=2,
        with_header=False,
    )

    assert read_csv(tmp_path / "part_1.csv") == [["0"], ["1"]]
    assert read_csv(tmp_path / "part_2.csv") == [["2"]]


def test_create_subfolder(tmp_path):
    result = FakeResultSet(["a"], [(1,)])

    CassandraCsv.export(
        result,
        output_dir=str(tmp_path),
        filename="deep",
        create_subfolder=True,
    )

    assert read_csv(tmp_path / "deep" / "deep.csv") == [["a"], ["1"]]


def test_empty_result_writes_no_file(tmp_path):
    result = FakeResultSet(["a"], [])

    CassandraCsv.export(result, output_dir=str(tmp_path), filename="empty")

    assert not (tmp_path / "empty.csv").exists()


def test_missing_output_dir_raises(tmp_path):
    result = FakeResultSet(["a"], [(1,)])

    with pytest.raises(ValueError, match="output directory"):
        CassandraCsv.export(result, output_dir=str(tmp_path / "nope"))


def test_csv_extension_is_stripped_from_filename(tmp_path):
    result = FakeResultSet(["a"], [(1,)])

    CassandraCsv.export(result, output_dir=str(tmp_path), filename="data.csv")

    assert (tmp_path / "data.csv").exists()
    assert not (tmp_path / "data.csv.csv").exists()
