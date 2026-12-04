"""Retry only explicit HTTP 429 failures, retaining Gradle downloads between attempts."""
from pathlib import Path
import re
import subprocess
import sys
import time

COMMAND = ["cargo", "tauri", "android", "build", "--debug", "--apk", "--target", "aarch64"]
DELAYS = [30, 60, 120, 240]

def rate_limited(text):
    return bool(re.search(r"(?:status(?: code)?|HTTP(?:/\S+)?)\s*[:=]?\s*429\b|\b429\s*[: -]\s*Too Many Requests|Too Many Requests", text, re.I))

def configure():
    path = Path("src-tauri/gen/android/gradle.properties")
    text = path.read_text() if path.exists() else ""
    values = {"org.gradle.workers.max": "2", "org.gradle.parallel": "false", "org.gradle.caching": "true"}
    lines = [line for line in text.splitlines() if line.partition("=")[0].strip() not in values]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines + [f"{k}={v}" for k, v in values.items()]) + "\n")

def main():
    configure()
    for attempt in range(len(DELAYS) + 1):
        print(f"Android build attempt {attempt + 1}/{len(DELAYS) + 1}", flush=True)
        output = []
        with Path(f"android-build-attempt-{attempt + 1}.log").open("w", encoding="utf-8") as log:
            process = subprocess.Popen(COMMAND, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
            for line in process.stdout:
                print(line, end="", flush=True)
                log.write(line)
                output.append(line)
            result = process.wait()
        if result == 0:
            return 0
        if not rate_limited("".join(output)) or attempt == len(DELAYS):
            return result
        delay = DELAYS[attempt]
        print(f"Dependency server returned HTTP 429; retaining cache and waiting {delay}s.", flush=True)
        time.sleep(delay)
    return 1

if __name__ == "__main__":
    sys.exit(main())
