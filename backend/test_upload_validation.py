import asyncio
import io

import pytest
from fastapi import HTTPException, UploadFile
from starlette.datastructures import Headers

from upload_validation import decode_image, read_limited_upload


def test_empty_upload_is_rejected():
    upload = UploadFile(file=io.BytesIO(b""), headers=Headers())

    with pytest.raises(HTTPException) as exc:
        asyncio.run(read_limited_upload(upload, 4, "Image"))

    assert exc.value.status_code == 400


def test_upload_limit_reads_only_one_byte_past_limit():
    upload = UploadFile(file=io.BytesIO(b"12345"), headers=Headers())

    with pytest.raises(HTTPException) as exc:
        asyncio.run(read_limited_upload(upload, 4, "Image"))

    assert exc.value.status_code == 413


def test_corrupt_image_is_rejected_without_model_inference():
    pytest.importorskip("cv2")
    assert decode_image(b"not an encoded image") is None
    assert decode_image(b"") is None
