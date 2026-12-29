import csv
import os
import time

import pytest

from cassandracsv import CassandraCsv

pytestmark = pytest.mark.integration

KEYSPACE = "csvtest"


def _connect(host):
    from cassandra.cluster import Cluster, NoHostAvailable

    try:
        cluster = Cluster([host], connect_timeout=10)
        return cluster, cluster.connect()
    except NoHostAvailable:
        raise ConnectionError(f"Cassandra not reachable at {host}:9042")


@pytest.fixture(scope="module")
def session():
    host = os.environ.get("CASSANDRA_TEST_HOST", "127.0.0.1")

    deadline = time.time() + 90
    while True:
        try:
            cluster, session = _connect(host)
            break
        except ConnectionError:
            if time.time() > deadline:
                pytest.skip(f"Cassandra not reachable at {host}:9042")
            time.sleep(2)

    session.execute(
        f"CREATE KEYSPACE IF NOT EXISTS {KEYSPACE} "
        "WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1}"
    )
    session.set_keyspace(KEYSPACE)
    session.execute("CREATE TABLE IF NOT EXISTS users (id int PRIMARY KEY, name text)")
    for i in range(5):
        session.execute("INSERT INTO users (id, name) VALUES (%s, %s)", (i, f"name{i}"))

    yield session

    session.execute(f"DROP KEYSPACE IF EXISTS {KEYSPACE}")
    cluster.shutdown()


def _read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def test_export_query_with_where_clause(session, tmp_path):
    # the library's raison d'être: COPY TO cannot do this
    result = session.execute("SELECT id, name FROM users WHERE id IN (1, 3)")

    CassandraCsv.export(result, output_dir=str(tmp_path), filename="users")

    assert _read(tmp_path / "users.csv") == [
        ["id", "name"],
        ["1", "name1"],
        ["3", "name3"],
    ]


def test_export_split_against_real_resultset(session, tmp_path):
    result = session.execute("SELECT id, name FROM users")

    CassandraCsv.export(
        result,
        output_dir=str(tmp_path),
        filename="part",
        max_rows_per_file=3,
    )

    files = sorted(tmp_path.glob("part_*.csv"))
    # each file holds up to 3 lines (header counts and is repeated per file);
    # rows arrive in token order, so compare content order-insensitively
    assert len(files) == 3
    assert [len(_read(f)) for f in files] == [3, 3, 2]
    all_rows = []
    for f in files:
        content = _read(f)
        assert content[0] == ["id", "name"]
        all_rows.extend(content[1:])
    assert sorted(all_rows, key=lambda r: int(r[0])) == [
        [str(i), f"name{i}"] for i in range(5)
    ]
