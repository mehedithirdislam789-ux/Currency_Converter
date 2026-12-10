
"""
Currency Converter - Windows Desktop Launcher.

Starts the Streamlit application locally and
opens it inside a native desktop window.
"""

import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

import webview


APP_NAME = "Currency Converter"


def get_application_directory():
    """Find the bundled application files."""

    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)

    return Path(__file__).resolve().parent


def find_free_port():
    """Find an available local TCP port."""

    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM,
    ) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for_server(url, process, timeout=45):
    """Wait until Streamlit is ready."""

    start_time = time.monotonic()

    while time.monotonic() - start_time < timeout:

        if process.poll() is not None:
            raise RuntimeError(
                "The Streamlit server stopped unexpectedly."
            )

        try:
            with urlopen(url, timeout=1):
                return

        except Exception:
            time.sleep(0.3)

    raise RuntimeError(
        "The Streamlit server did not start in time."
    )


def main():
    """Launch Currency Converter in a desktop window."""

    app_directory = get_application_directory()
    app_file = app_directory / "app.py"

    if not app_file.exists():
        raise FileNotFoundError(
            f"Application file not found: {app_file}"
        )

    port = find_free_port()

    url = f"http://127.0.0.1:{port}"

    environment = os.environ.copy()

    environment["STREAMLIT_GLOBAL_DEVELOPMENT_MODE"] = "false"

    environment["PYTHONPATH"] = (
        str(app_directory)
        + os.pathsep
        + environment.get("PYTHONPATH", "")
    )

    if getattr(sys, "frozen", False):
        command = [
            sys.executable,
            "--desktop-streamlit",
            str(app_file),
            str(port),
        ]

    else:
        command = [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(app_file),
            "--server.address",
            "127.0.0.1",
            "--server.port",
            str(port),
            "--server.headless",
            "true",
            "--browser.gatherUsageStats",
            "false",
        ]

    process = subprocess.Popen(
        command,
        cwd=str(app_directory),
        env=environment,
    )

    try:
        wait_for_server(
            f"{url}/_stcore/health",
            process,
        )

        webview.create_window(
            APP_NAME,
            url,
            width=1100,
            height=780,
            min_size=(800, 600),
            resizable=True,
        )

        webview.start(
            gui="edgechromium",
            debug=False,
        )

    finally:
        if process.poll() is None:
            process.terminate()

            try:
                process.wait(timeout=5)

            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == "__main__":
    if (
        len(sys.argv) >= 4
        and sys.argv[1] == "--desktop-streamlit"
    ):
        from streamlit.web import cli as stcli

        sys.argv = [
            "streamlit",
            "run",
            sys.argv[2],
            "--server.address",
            "127.0.0.1",
            "--server.port",
            sys.argv[3],
            "--server.headless",
            "true",
            "--browser.gatherUsageStats",
            "false",
        ]

        sys.exit(stcli.main())

    main()
