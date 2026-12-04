"""Use the validated NDK supplied by the GitHub hosted runner; never download NDK."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import time

def version_key(path):
    return tuple(int(n) for n in re.findall(r"\d+", path.name))

def valid_ndk(path):
    return (path / "source.properties").is_file() and (path / "toolchains/llvm/prebuilt/linux-x86_64/bin/clang").is_file()

def select_ndk(sdk, environ):
    preferred = [Path(environ[k]) for k in ("NDK_HOME", "ANDROID_NDK_HOME", "ANDROID_NDK") if environ.get(k)]
    installed = sorted((sdk / "ndk").glob("*"), key=version_key, reverse=True)
    for path in preferred + installed:
        if valid_ndk(path):
            return path.resolve()
    raise RuntimeError("No complete preinstalled NDK found. Use GitHub-hosted ubuntu-24.04 (x64). No NDK archive was downloaded.")

def ensure_packages(sdk):
    required = {"platforms;android-35": sdk / "platforms/android-35/android.jar", "build-tools;35.0.0": sdk / "build-tools/35.0.0/aapt2"}
    missing = [name for name, marker in required.items() if not marker.is_file()]
    if not missing:
        print("Android platform and build tools are already installed.")
        return
    sdkmanager = shutil.which("sdkmanager")
    if not sdkmanager:
        raise RuntimeError("sdkmanager is unavailable")
    for attempt in range(3):
        result = subprocess.run([sdkmanager, *missing], check=False)
        missing = [name for name in missing if not required[name].is_file()]
        if result.returncode == 0 and not missing:
            return
        if attempt < 2:
            time.sleep(30 * (attempt + 1))
    raise RuntimeError("Android platform/build-tools installation failed after 3 attempts; see preceding SDK error.")

def main():
    sdk_value = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if not sdk_value:
        raise RuntimeError("ANDROID_HOME is missing")
    sdk = Path(sdk_value).resolve()
    ndk = select_ndk(sdk, os.environ)
    print(f"Using preinstalled NDK: {ndk}", flush=True)
    with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as env:
        env.write(f"ANDROID_HOME={sdk}\nNDK_HOME={ndk}\n")
    ensure_packages(sdk)

if __name__ == "__main__":
    main()
