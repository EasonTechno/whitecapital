"""Run from a Linux x86_64 host with Python 3.9+. No third-party modules required."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

sys.dont_write_bytecode = True
from install import install

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
TARGETS = (
    ("Linux", "Linux", "WhiteCapital.x86_64"),
    ("Windows", "Windows Desktop", "WhiteCapital.exe"),
)


def run(binary, *args, env, cwd=ROOT):
    print(f"\n>>> {binary.name} --headless {' '.join(args)}", flush=True)
    result = subprocess.run(
        [binary, "--headless", *args], env=env, cwd=cwd, timeout=300,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
    )
    print("\n".join(line for line in result.stdout.splitlines() if not line.startswith("ADDING: ")), flush=True)
    result.check_returncode()
    # Some script and export errors still yield a zero exit status in Godot.
    if re.search(r"(?:ERROR|SCRIPT ERROR|Parse Error):", result.stdout):
        raise RuntimeError("Godot logged an error")


def verify_export(target, binary):
    with binary.open("rb") as exe, binary.with_suffix(".pck").open("rb") as pack:
        if target == "Linux":
            valid = exe.read(6) == b"\x7fELF\x02\x01"
            exe.seek(18)
            valid = valid and exe.read(2) == b"\x3e\x00"  # EM_X86_64
        else:
            valid = exe.read(2) == b"MZ"
            exe.seek(0x3C)
            exe.seek(int.from_bytes(exe.read(4), "little"))
            valid = valid and exe.read(6) == b"PE\x00\x00\x64\x86"  # AMD64
        if not valid or pack.read(4) != b"GDPC":
            raise RuntimeError(f"Invalid {target} x86_64 export")


def package(folder, archive):
    files = [(p, p.name) for p in sorted(folder.iterdir()) if p.is_file()]
    for p in sorted((ROOT / "notices").rglob("*")):
        if p.is_file() and not p.name.startswith("."):
            files.append((p, p.relative_to(ROOT).as_posix()))
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zipped:
        for path, name in files:
            # Fixed timestamp, sorted paths and Unix modes keep ZIP metadata stable.
            entry = ZipInfo(name)
            entry.external_attr = (0o100755 if name.endswith(".x86_64") else 0o100644) << 16
            entry.compress_type = ZIP_DEFLATED
            with path.open("rb") as src, zipped.open(entry, "w") as dst:
                shutil.copyfileobj(src, dst)
    with ZipFile(archive) as zipped:
        if zipped.testzip():
            raise RuntimeError(f"ZIP checksum failed: {archive.name}")


def prepare(work, env, android=False):
    if not (ROOT / "project.godot").is_file() or not (ROOT / "tests/smoke.gd").is_file():
        raise FileNotFoundError("Expected project.godot and tests/smoke.gd")
    env.update(GODOT_SILENCE_ROOT_WARNING="1", XDG_CONFIG_HOME=str(work / "config"),
               XDG_CACHE_HOME=str(work / "cache"))
    if env.get("GODOT_BIN"):
        editor = Path(env["GODOT_BIN"]).resolve()
    else:
        env["XDG_DATA_HOME"] = str(work)
        editor = install(work, android=android)
    version = subprocess.check_output([editor, "--version"], env=env, text=True).strip()
    if not version.startswith("4.5.1.stable."):
        raise RuntimeError(f"Expected Godot 4.5.1 stable, got {version}")
    subprocess.run([sys.executable, "ci/check_models.py"], cwd=ROOT, env=env, check=True)
    # Keep any test saves separate from normal user:// data.
    test_env = dict(env, XDG_DATA_HOME=str(work / "saves"))
    run(editor, "--import", env=env)
    for name in ("smoke", "planner_test", "blueprints", "projects", "production", "campaign"):
        run(editor, "--script", f"res://tests/{name}.gd", env=test_env)
    for name in ("interaction", "mobile"):
        isolated = dict(test_env, WHITE_CAPITAL_TEST="isolated", XDG_DATA_HOME=str(work / name))
        run(editor, "--script", f"res://tests/{name}.gd", env=isolated)
    return editor, test_env


def build(work):
    env = dict(os.environ)
    editor, test_env = prepare(work, env)
    archives = []
    for target, preset, filename in TARGETS:
        folder = work / target
        folder.mkdir()
        binary = folder / filename
        run(editor, "--export-release", preset, str(binary), env=env)
        verify_export(target, binary)
        if target == "Linux":
            binary.chmod(0o755)
            run(binary, "--quit-after", "5", env=test_env, cwd=folder)
        archive = work / f"WhiteCapital-{target}-x86_64.zip"
        package(folder, archive)
        archives.append(archive)
    DIST.mkdir(exist_ok=True)
    checksums = []
    for archive in archives:
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        checksums.append(f"{digest}  {archive.name}\n")
        shutil.copyfile(archive, DIST / archive.name)
    (DIST / "SHA256SUMS").write_text("".join(checksums), encoding="ascii")
    print("".join(checksums), end="")


if __name__ == "__main__":
    with TemporaryDirectory(prefix=".whitecapital-") as tmp:
        build(Path(tmp))
