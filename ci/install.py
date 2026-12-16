"""Install the pinned Linux editor and requested Godot templates in a temporary directory."""
import hashlib
from http.client import HTTPException
import io
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile
import zlib

RELEASE = "4.5.1-stable"
MIRRORS = (
    f"https://godot-releases.nbg1.your-objectstorage.com/{RELEASE}/",
    f"https://github.com/godotengine/godot-builds/releases/download/{RELEASE}/",
)
EDITOR_SHA256 = "02ec53d1cc7dbb9cc6355393c61b9ab43d1244751a124f10248a4802830788cd"

# Inclusive byte ranges of the raw DEFLATE streams in the official 4.5.1-stable
# template archive. Fetch only the selected platform(s) on each runner.
# Digests are for the compressed streams, checked before decompression.
TEMPLATES = {
    "linux_release.x86_64": (
        822016764, 848519873,
        "113bd64c0b7df15295ea19e6386cf6a2e61db169c1030dcb5735d0d275e821bf",
    ),
    "windows_release_x86_64.exe": (
        1321800877, 1355588856,
        "c4055f9e0d84830c5c7706aa0e1a3a003c1cf497ec938f7469742c7e9e99d3ef",
    ),
}
ANDROID_TEMPLATE = {
    "android_release.apk": (
        122993644, 224290184,
        "e3a525d402e785a539cc67f8b6c7b031abbe74f787b58a8f2bad471c45048957",
    ),
}


def fetch(filename, checksum, span=None, mirrors=MIRRORS):
    for base in mirrors:
        print(f"Fetching {base}{filename} {span or ''}", flush=True)
        request = Request(base + filename)
        if span:
            request.add_header("Range", f"bytes={span[0]}-{span[1]}")
        try:
            with urlopen(request, timeout=120) as response:
                if span and response.status != 206:
                    raise ValueError("HTTP range requests are required")
                limit = span[1] - span[0] + 1 if span else 80 * 1024 * 1024
                data = response.read(limit + 1)
            if hashlib.sha256(data).hexdigest() != checksum:
                raise ValueError("SHA-256 mismatch")
            return data
        except (OSError, ValueError, HTTPException) as error:
            print(f"Download failed: {error}", flush=True)
    raise RuntimeError(f"Could not verify {filename}. See ci/README.md for offline setup.")


def install(data_dir: Path, android=False):
    editor = data_dir / "godot-bin"
    archive = fetch(f"Godot_v{RELEASE}_linux.x86_64.zip", EDITOR_SHA256)
    with ZipFile(io.BytesIO(archive)) as zipped:
        editor.write_bytes(zipped.read(f"Godot_v{RELEASE}_linux.x86_64"))
    del archive
    editor.chmod(0o755)
    templates = data_dir / "godot/export_templates/4.5.1.stable"
    templates.mkdir(parents=True)
    requested = ANDROID_TEMPLATE if android else TEMPLATES
    for name, (start, end, digest) in requested.items():
        payload = fetch(f"Godot_v{RELEASE}_export_templates.tpz", digest, (start, end))
        (templates / name).write_bytes(zlib.decompress(payload, -zlib.MAX_WBITS))
    (templates / "version.txt").write_text("4.5.1.stable\n", encoding="utf-8")
    return editor
