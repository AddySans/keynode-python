from __future__ import annotations
from typing import Optional


class ImagesResource:
    """Pre-built image catalog."""

    def __init__(self, client):
        self._client = client

    def list(self, *, category: Optional[str] = None, gpu_required: Optional[bool] = None) -> list[dict]:
        params = {}
        if category:
            params["category"] = category
        if gpu_required is not None:
            params["gpu_required"] = str(gpu_required).lower()
        return self._client.get("/images/", params=params)

    def get(self, image_id: str) -> dict:
        return self._client.get(f"/images/{image_id}")
