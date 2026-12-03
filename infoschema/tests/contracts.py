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


def native_inventory(db, name):
    pragma, keys = NATIVE_INVENTORIES[name]
    result = rows(db, f"PRAGMA {pragma}")
    if name == "compile_options":
        result = [(option.partition("=")[0], option.partition("=")[2]) for option, in result]
    return sorted(result, key=lambda row: tuple(row[column] for column in keys))


def declarations(db, name):
    return rows(db, "SELECT name, type, hidden FROM pragma_table_xinfo(?) ORDER BY cid", (name,))


def compare(db, name):
    """Read both sides after warming the native PRAGMA modules."""
    query = REFERENCES[name]
    rows(db, query)
    expected = rows(db, query)
    actual = rows(db, f"SELECT * FROM {name}")
    assert_rows(name, actual, expected)
    return actual


def assert_rows(name, actual, expected):
    if name == "is__functions":
        assert Counter(actual) == Counter(expected)
        keys = [(row[1], row[0], row[4]) for row in actual]
        assert keys == sorted(keys)
    else:
        assert actual == expected
