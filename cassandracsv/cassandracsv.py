from __future__ import annotations

import csv
import os
import re
from collections.abc import Iterator, Sequence
from typing import Any, Protocol


class ResultSet(Protocol):
    """The slice of a driver's ResultSet that export() relies on."""

    column_names: Sequence[str]

    def __iter__(self) -> Iterator[Sequence[Any]]: ...


class CassandraCsv:
    """Streams a Cassandra query result to CSV file(s).

    Each export uses a fresh instance, so concurrent exports never share
    state. Rows are written as they are consumed from the result set,
    keeping memory usage constant regardless of result size.
    """

    def __init__(
        self,
        output_dir: str | None = None,
        filename: str = "output",
        separator: str = ",",
        with_header: bool = True,
        create_subfolder: bool = False,
        max_rows_per_file: int = 0,
    ):
        if not output_dir or not os.path.isdir(output_dir):
            raise ValueError("You must set an output directory")

        self.output_dir = output_dir
        self.separator = separator
        self.with_header = with_header
        self.create_subfolder = create_subfolder
        self.max_rows_per_file = max_rows_per_file

        # prepare filename.
        filename = re.sub(r"\.csv$", "", filename)
        self.clean_filename = filename
        self.filename = f"{filename}_%(partition)s" if max_rows_per_file else filename

        self._file_pool = 0
        self._current_file = None
        self._writer = None
        self._rows_in_file = 0

    @classmethod
    def export(
        cls,
        result: ResultSet,
        max_rows_per_file: int = 0,
        output_dir: str | None = None,
        filename: str = "output",
        separator: str = ",",
        with_header: bool = True,
        create_subfolder: bool = False,
    ) -> None:
        """Export a query result to CSV.

        Options match the README: ``max_rows_per_file`` splits the output into
        files of at most that many lines (the header counts toward the
        limit and is repeated per file); use 0 for a single file.
        """
        exporter = cls(
            output_dir=output_dir,
            filename=filename,
            separator=separator,
            with_header=with_header,
            create_subfolder=create_subfolder,
            max_rows_per_file=max_rows_per_file,
        )
        exporter._export(result)

    def _export(self, result: ResultSet) -> None:
        header: list[str] | None = (
            list(result.column_names) if self.with_header else None
        )
        try:
            for row in result:
                self._write_row(list(row), header)
        finally:
            self._close_file()

    def _write_row(self, row: list[Any], header: list[str] | None) -> None:
        if self._writer is None:
            self._open_file(header)
        self._writer.writerow(row)
        self._rows_in_file += 1
        if self.max_rows_per_file and self._rows_in_file >= self.max_rows_per_file:
            self._close_file()  # rotate on the next row

    def _open_file(self, header: list[str] | None) -> None:
        self._file_pool += 1
        path = self.output_dir
        if self.create_subfolder:
            path = os.path.join(path, self.clean_filename)
            os.makedirs(path, exist_ok=True)

        if self.max_rows_per_file:
            name = f"{self.filename % {'partition': self._file_pool}}.csv"
        else:
            name = f"{self.filename}.csv"

        # the file stays open while rows stream in; _close_file() rotates
        # or finalizes it
        self._current_file = open(  # noqa: SIM115
            os.path.join(path, name), "w", newline="", encoding="utf-8"
        )
        self._writer = csv.writer(self._current_file, delimiter=self.separator)
        self._rows_in_file = 0
        if header is not None:
            self._writer.writerow(header)
            self._rows_in_file = 1

    def _close_file(self) -> None:
        if self._current_file is not None:
            self._current_file.close()
            self._current_file = None
            self._writer = None
            self._rows_in_file = 0
