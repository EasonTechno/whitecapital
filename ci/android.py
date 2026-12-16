"""Export and verify the Android ARM64 APK on Linux x86_64."""
import hashlib
import io
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.dont_write_bytecode = True
from build import DIST, prepare, run
from install import fetch

SDK_MIRRORS = ("https://dl.google.com/android/repository/",)
JRE_MIRRORS = ("https://github.com/adoptium/temurin17-binaries/releases/download/jdk-17.0.21.1%2B2/",)
PACKAGE = "com.gitee.easonzyc.whitecapital"
APK = "WhiteCapital-Android-arm64-v8a.apk"
KEY_PREFIX = "GODOT_ANDROID_KEYSTORE_RELEASE_"


def install_sdk(sdk):
    archives = (
        ("platform-tools_r35.0.2-linux.zip", sdk,
         "acfdcccb123a8718c46c46c059b2f621140194e5ec1ac9d81715be3d6ab6cd0a"),
        ("build-tools_r35_linux.zip", sdk / "build-tools",
         "bd3a4966912eb8b30ed0d00b0cda6b6543b949d5ffe00bea54c04c81e1561d88"),
    )
    for name, folder, digest in archives:
        with ZipFile(io.BytesIO(fetch(name, digest, mirrors=SDK_MIRRORS))) as archive:
            archive.extractall(folder)
            for entry in archive.infolist():
                if entry.external_attr >> 16 & 0o111:
                    (folder / entry.filename).chmod(0o755)
    (sdk / "build-tools/android-15").rename(sdk / "build-tools/35.0.0")


def toolchain(work, env):
    # Stock Godot template export only needs java and keytool, not Gradle/NDK.
    if not env.get("JAVA_HOME"):
        java = work / "jre"
        java.mkdir()
        release = fetch("OpenJDK17U-jre_x64_linux_hotspot_17.0.21.1_2.tar.gz",
                        "5a092a0bc21de4c3d855480edd7945be9cfe157b38cdb84dac280511893bb009",
                        mirrors=JRE_MIRRORS)
        subprocess.run(["tar", "-xzf", "-", "-C", java, "--strip-components=1"],
                       input=release, check=True, env=env, timeout=120)
        env["JAVA_HOME"] = str(java)
    env["PATH"] = str(Path(env["JAVA_HOME"]) / "bin") + os.pathsep + env["PATH"]
    if not env.get("ANDROID_HOME"):
        install_sdk(work / "sdk")
        env["ANDROID_HOME"] = str(work / "sdk")
    tools = Path(env["ANDROID_HOME"]) / "build-tools/35.0.0"
    for name in ("aapt", "zipalign", "apksigner"):
        if not os.access(tools / name, os.X_OK):
            raise FileNotFoundError(f"Expected Android SDK tool {tools / name}")
    return tools


def sign(work, env, tools, unsigned):
    key = {key[len(KEY_PREFIX):]: value for key, value in os.environ.items()
           if key.startswith(KEY_PREFIX) and value}
    if key:
        if not all(key.get(field) for field in ("PATH", "USER", "PASSWORD")):
            raise ValueError("Incomplete Android signing configuration. See ci/README.md.")
        keystore = Path(key["PATH"]).resolve(strict=True)
        alias, password = key["USER"], key["PASSWORD"]
        print("Signing with the supplied Android keystore.", flush=True)
    else:
        print("Temporary test signature. Future builds cannot update this APK in place.", flush=True)
        keystore = work / "test.p12"
        alias, password = "androiddebugkey", secrets.token_hex(24)
        subprocess.run([
            "keytool", "-genkeypair", "-storetype", "PKCS12", "-keystore", keystore,
            "-storepass:env", "STOREPASS", "-alias", alias, "-keyalg", "RSA",
            "-keysize", "2048", "-validity", "10000",
            "-dname", "CN=Android Debug,O=WhiteCapital,C=CN",
        ], check=True, env=dict(env, STOREPASS=password), timeout=60)
    apk = work / APK
    subprocess.run([
        tools / "apksigner", "sign", "--ks", keystore, "--ks-key-alias", alias,
        "--ks-pass", "env:STOREPASS", "--key-pass", "env:KEYPASS",
        "--v4-signing-enabled", "false", "--out", apk, unsigned,
    ], check=True, env=dict(env, STOREPASS=password, KEYPASS=key.get("KEY_PASSWORD", password)),
       timeout=120)
    return apk


def verify(env, tools, apk):
    subprocess.run([tools / "zipalign", "-c", "-P", "16", "4", apk], check=True, env=env)
    subprocess.run([tools / "apksigner", "verify", "--verbose", apk], check=True, env=env)
    info = subprocess.check_output([tools / "aapt", "dump", "badging", apk], env=env, text=True)
    for line in info.splitlines():
        if line.startswith(("package:", "sdkVersion:", "targetSdkVersion:", "application-label:",
                            "native-code:", "uses-permission:")):
            print(line)
    if f"package: name='{PACKAGE}'" not in info or "native-code: 'arm64-v8a'" not in info.splitlines():
        raise RuntimeError("Unexpected package ID or device architecture")
    permissions = [line for line in info.splitlines() if line.startswith("uses-permission:")]
    if permissions != ["uses-permission: name='android.permission.VIBRATE'"]:
        raise RuntimeError("Unexpected Android permissions")
    with ZipFile(apk) as zipped:
        for name in ("assets/project.binary", "classes.dex", "lib/arm64-v8a/libgodot_android.so"):
            if zipped.getinfo(name).file_size == 0:
                raise RuntimeError(f"Empty APK entry: {name}")
        if zipped.testzip():
            raise RuntimeError("APK checksum verification failed")


def build(work):
    # Signing credentials are only passed to apksigner, never to the game or its tests.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GODOT_ANDROID_KEYSTORE_")}
    tools = toolchain(work, env)
    editor, _ = prepare(work, env, android=True)
    unsigned = work / "unsigned.apk"
    run(editor, "--export-release", "Android", str(unsigned), env=env)
    apk = sign(work, env, tools, unsigned)
    verify(env, tools, apk)
    DIST.mkdir(exist_ok=True)
    shutil.copyfile(apk, DIST / APK)
    digest = hashlib.sha256(apk.read_bytes()).hexdigest()
    check = f"{digest}  {APK}\n"
    (DIST / (APK + ".sha256")).write_text(check, encoding="ascii")
    print(check, end="")


if __name__ == "__main__":
    with TemporaryDirectory(prefix=".whitecapital-android-") as tmp:
        build(Path(tmp))
