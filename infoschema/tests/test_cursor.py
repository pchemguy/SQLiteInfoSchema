import os
from pathlib import Path
import shlex
import subprocess
import sys

import pytest


def test_interleaved_sql_scans(db):
    db.execute("SELECT isa()")
    query = "SELECT rowid,name,narg FROM information_schema.zz__functions"
    expected = db.execute(query).fetchall()
    first = db.execute(query)
    second = db.execute(query)
    assert first.fetchmany(3) == expected[:3]
    assert second.fetchone() == expected[0]
    first.close()
    assert second.fetchall() == expected[1:]
    second.close()
    assert db.execute(query).fetchone() == expected[0]
    assert [r[0] for r in expected] == list(range(1, len(expected) + 1))


@pytest.mark.parametrize("case", ["cursor", "faults", "readonly"])
def test_native_callbacks(case, tmp_path, build_root, sqlite_runtime):
    source = Path(__file__).with_name("native") / f"{case}.c"
    include = build_root / "include"
    dispatcher = build_root / "build/tsrc"
    env = os.environ.copy()
    if sys.platform == "win32":
        exe = tmp_path / f"{case}.exe"
        cmd = ["cl", "/nologo", f"/I{include}", f"/I{dispatcher}", str(source), f"/Fe:{exe}",
               str(build_root / "lib/import/sqlite3.lib")]
        env["PATH"] = str(build_root / "bin") + os.pathsep + env["PATH"]
    else:
        exe = tmp_path / case
        library, _ = sqlite_runtime
        cmd = [*shlex.split(env.get("CC", "cc")), "-std=c99", "-Wall", "-Wextra",
               "-I", str(include), "-I", str(dispatcher), str(source), str(library),
               f"-Wl,-rpath,{library.parent}", "-o", str(exe)]
    subprocess.run(cmd, cwd=tmp_path, check=True)
    if case == "readonly":
        env.pop("OMIT_INFOSCHEMA_AUTOACTIVATE", None)
        subprocess.run([str(exe)], cwd=tmp_path, env=env, check=True)
        env["OMIT_INFOSCHEMA_AUTOACTIVATE"] = "1"
    subprocess.run([str(exe)], cwd=tmp_path, env=env, check=True)
