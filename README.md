# Cassandra CSV

[![CI](https://github.com/wmarquardt/cassandra-csv/actions/workflows/ci.yaml/badge.svg)](https://github.com/wmarquardt/cassandra-csv/actions/workflows/ci.yaml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Python package to export Cassandra query results to CSV format.

Cassandra's `COPY` function does not export data with a **WHERE** clause. If you
need to export the result of an arbitrary query to CSV, run the query with the
DataStax Python driver and pass the result set to `CassandraCsv.export()`.

## Install

Requires Python 3.9 or newer.

```shell
pip install cassandra-csv
```

## Usage

```python
from cassandra.cluster import Cluster
from cassandracsv import CassandraCsv

cluster = Cluster()
session = cluster.connect("database")

result = session.execute("SELECT foo FROM bar WHERE foobar = 2")

CassandraCsv.export(
    result,
    output_dir="/tmp",
    filename="export_file",
)
```

## Options

| Name | Type | Default | Description |
| ---- | ---- | ------- | ----------- |
| `max_rows_per_file` | int | 0 | Max number of rows per CSV file. The output is split into multiple files until the whole result set is exported. Use 0 to export everything to a single file. |
| `output_dir` | string | — | Output directory. Required. |
| `filename` | string | `output` | File name (without extension). |
| `separator` | string | `,` | Field separator. |
| `with_header` | boolean | `True` | Write a header row with the column names (or aliases) of the query. |
| `create_subfolder` | boolean | `False` | Create a subfolder named after `filename` to store the output files. |

## Development

Requires [uv](https://docs.astral.sh/uv/). A [Makefile](Makefile) wraps the
common tasks (`make help` lists them all):

```shell
make setup    # create the environment and install dev dependencies
make format   # format the code
make lint     # lint
make test     # unit tests (integration tests skip if no Cassandra is running)
make check    # everything CI runs: format check + lint + full test suite
```

The integration tests run against a real Cassandra in Docker. To run them on
demand without `make check`:

```shell
docker compose up -d --wait
uv run pytest
docker compose down
```

## License

[MIT](LICENSE)
