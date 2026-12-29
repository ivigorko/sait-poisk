"""Запускаем тот же Chromium, которым проверяем вёрстку, и передаём его Lighthouse."""

import os
import socket
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as runtime:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        browser = runtime.chromium.launch(
            args=[
                f"--remote-debugging-port={port}",
                "--remote-debugging-address=127.0.0.1",
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1",
            ]
        )
        try:
            print("Chromium", browser.version, flush=True)
            script = Path(__file__).with_name("performance.mjs")
            return subprocess.run(
                ["node", str(script), *sys.argv[1:]],
                check=False,
                env={**os.environ, "QA_CHROMIUM_PORT": str(port)},
            ).returncode
        finally:
            browser.close()


if __name__ == "__main__":
    sys.exit(main())
