# Cassandra CSV

[![CI](https://github.com/wmarquardt/cassandra-csv/actions/workflows/ci.yaml/badge.svg)](https://github.com/wmarquardt/cassandra-csv/actions/workflows/ci.yaml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Python package to export Cassandra query results to CSV format.

Cassandra's `COPY` function does not export data with a **WHERE** clause. If you
need to export the result of an arbitrary query to CSV, run the query with the
DataStax Python driver and pass the result set to `CassandraCsv.export()`.

## Install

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
| `max_file_size` | int | 0 | Max number of lines per CSV file. The output is split into multiple files until the whole result set is exported. Use 0 to export everything to a single file. |
| `output_dir` | string | — | Output directory. Required. |
| `filename` | string | `output` | File name (without extension). |
| `separator` | string | `,` | Field separator. |
| `with_header` | boolean | `True` | Write a header row with the column names (or aliases) of the query. |
| `create_subfolder` | boolean | `False` | Create a subfolder named after `filename` to store the output files. |

## Development

Requires [uv](https://docs.astral.sh/uv/).

```shell
uv sync              # create the environment and install dev dependencies
uv run ruff format   # format the code
uv run ruff check    # lint
uv run pytest        # unit tests (integration tests skip if no Cassandra is running)
```

The integration tests run against a real Cassandra. Start one with Docker:

```shell
docker compose up -d --wait
uv run pytest        # unit + integration
docker compose down
```

## License

[MIT](LICENSE)
