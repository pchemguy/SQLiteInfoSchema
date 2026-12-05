"""Read the reviewed SQL oracles and compare connection-local results."""
from collections import Counter
from pathlib import Path
import re


REFERENCE_FILE = Path(__file__).resolve().parents[2] / "docs/dev/spec/shortcuts.md"
REFERENCES = dict(re.findall(
    r"^## (\w+)\n(?:(?!^## ).)*?^```sql\n(.*?)\n```",
    REFERENCE_FILE.read_text(encoding="utf-8"), re.MULTILINE | re.DOTALL,
))


def rows(db, sql, params=()):
    return db.execute(sql, params).fetchall()


NATIVE_INVENTORIES = {
    "collations": ("collation_list", (0,)),
    "compile_options": ("compile_options", (0,)),
    "databases": ("database_list", (0,)),
    "functions": ("function_list", (1, 0, 4)),
    "pragmas": ("pragma_list", (0,)),
}

STATS_SQL_MODULES = {
    ("pragma_journal_mode",),
    ("pragma_database_list",),
    ("pragma_function_list",),
    ("pragma_collation_list",),
    ("pragma_module_list",),
}


def native_inventory(db, name):
    pragma, keys = NATIVE_INVENTORIES[name]
    result = rows(db, f"PRAGMA {pragma}")
    if name == "compile_options":
        result = [(option.partition("=")[0], option.partition("=")[2]) for option, in result]
    return sorted(result, key=lambda row: tuple(row[column] for column in keys))


def declarations(db, name):
    schema, separator, table = name.rpartition(".")
    scope = f'"{schema}".' if separator else ""
    quoted_table = "'" + table.replace("'", "''") + "'"
    return [(column, kind, hidden) for _, column, kind, _, _, _, hidden
            in rows(db, f"PRAGMA {scope}table_xinfo({quoted_table})")]


def compare(db, name):
    """Read both sides after warming the native PRAGMA modules."""
    query = REFERENCES[name.rsplit(".", 1)[-1]]
    rows(db, query)
    expected = rows(db, query)
    actual = rows(db, f"SELECT * FROM {name}")
    assert_rows(name, actual, expected)
    return actual


def assert_rows(name, actual, expected):
    name = name.rsplit(".", 1)[-1]
    if name == "functions":
        assert Counter(actual) == Counter(expected)
        keys = [(row[1], row[0], row[4]) for row in actual]
        assert keys == sorted(keys)
    elif name in ("tables_columns", "views_columns"):
        assert Counter(actual) == Counter(expected)
    else:
        assert actual == expected
