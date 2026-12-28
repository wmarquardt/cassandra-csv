class FakeResultSet:
    """Mimics the two attributes of a driver's ResultSet that export() uses."""

    def __init__(self, column_names, rows):
        self.column_names = column_names
        self._rows = rows

    def __iter__(self):
        return iter(self._rows)
