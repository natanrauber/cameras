import os
import re

# Set the desired width and height for displaying frames
display_height: int = 768
display_width: int = int((display_height * (16 / 9)) / 2)

restart_interval = 60 * 10  # reload time in seconds


def _load_stream_urls() -> list[str]:
    """Load camera stream URLs from the environment.

    Set either CAMERA_STREAM_URLS (comma-separated) or the numbered
    variables CAMERA_STREAM_URL_1, CAMERA_STREAM_URL_2, ... (preferred
    if a URL itself contains a comma). See .env.example for the format.
    The URLs contain credentials, so they must never be committed.
    """
    combined = os.environ.get("CAMERA_STREAM_URLS", "").strip()
    if combined:
        urls = [url.strip() for url in combined.split(",") if url.strip()]
    else:
        urls = []
        index = 1
        while True:
            url = os.environ.get(f"CAMERA_STREAM_URL_{index}", "").strip()
            if not url:
                break
            urls.append(url)
            index += 1

    if not urls:
        raise RuntimeError(
            "No camera stream URLs configured. Set the CAMERA_STREAM_URLS "
            "environment variable (comma-separated stream URLs) or the "
            "numbered variables CAMERA_STREAM_URL_1, CAMERA_STREAM_URL_2, "
            "... before starting the app. See .env.example for the format; "
            "never commit real stream URLs, they contain credentials."
        )

    for position, url in enumerate(urls, start=1):
        if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
            # Name only the position, never echo the value: it may
            # contain credentials.
            raise RuntimeError(
                f"Stream URL #{position} from the environment is not a "
                "valid URL (expected something like "
                "rtsp://<user>:<password>@<host>:<port>/<path>)."
            )
    return urls


# List of stream URLs, loaded from the environment (see above).
stream_urls: list[str] = _load_stream_urls()
