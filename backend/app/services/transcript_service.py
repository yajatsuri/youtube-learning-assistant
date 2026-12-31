import os
import re
import logging

import requests
from dotenv import load_dotenv

from app.exceptions.custom_exceptions import (
    InvalidYoutubeUrlError,
    TranscriptUnavailableError
)

load_dotenv()

logger = logging.getLogger(__name__)

SUPADATA_API_KEY = os.getenv("SUPADATA_API_KEY")


def extract_video_id(url: str):

    logger.info("Extracting video ID from URL")

    pattern = r"(?:v=|\/)([0-9A-Za-z_-]{11})"

    match = re.search(pattern, url)

    if not match:

        raise InvalidYoutubeUrlError(
            "Invalid YouTube URL"
        )

    return match.group(1)


def get_transcript(youtube_url: str, with_timestamps: bool = False):

    logger.info(
        "Fetching transcript from Supadata"
    )

    try:

        response = requests.get(
            "https://api.supadata.ai/v1/transcript",
            headers={
                "x-api-key": SUPADATA_API_KEY
            },
            params={
                "url": youtube_url,
                # Supadata returns timestamped segment objects when text=false.
                # Keep plain text as the default for the existing summary flow.
                "text": "false" if with_timestamps else "true"
            },
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        transcript = data.get("content")

        if not transcript:
            raise TranscriptUnavailableError(
                "Transcript not found."
            )

        if with_timestamps:
            if not isinstance(transcript, list):
                raise TranscriptUnavailableError(
                    "Supadata did not return timestamped transcript segments."
                )

            segments = [
                {
                    "text": item.get("text", "").strip(),
                    "start_ms": item.get("offset"),
                    "duration_ms": item.get("duration"),
                }
                for item in transcript
                if isinstance(item, dict) and item.get("text", "").strip()
            ]

            if not segments:
                raise TranscriptUnavailableError(
                    "Transcript did not contain any usable segments."
                )

            return segments

        return transcript

    except Exception as e:

        logger.exception(
            "Supadata transcript fetch failed"
        )

        raise TranscriptUnavailableError(
            str(e)
        )
