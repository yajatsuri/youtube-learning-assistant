def clock(seconds: float) -> str:
    """83.4 -> '1:23', 3725 -> '1:02:05'."""
    total = int(seconds)
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def youtube_url(youtube_id: str, seconds: float) -> str:
    return f"https://youtu.be/{youtube_id}?t={int(seconds)}"
