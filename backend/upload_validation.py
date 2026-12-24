"""Bounded upload helpers shared by API routes and tests."""

from fastapi import HTTPException, UploadFile


async def read_limited_upload(file: UploadFile, max_bytes: int, kind: str) -> bytes:
    """Read one upload within its endpoint limit and reject empty files."""
    contents = await file.read(max_bytes + 1)
    if not contents:
        raise HTTPException(status_code=400, detail=f"{kind} upload is empty")
    if len(contents) > max_bytes:
        raise HTTPException(status_code=413, detail=f"{kind} upload exceeds the size limit")
    return contents


def decode_image(contents: bytes):
    """Decode an uploaded image and return None for corrupt or unsupported data."""
    if not contents:
        return None

    # Keep image/model dependencies out of upload-limit-only tests and tooling.
    import cv2
    import numpy as np

    encoded = np.frombuffer(contents, np.uint8)
    return cv2.imdecode(encoded, cv2.IMREAD_COLOR)
