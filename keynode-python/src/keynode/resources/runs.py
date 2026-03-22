from __future__ import annotations
from typing import Any
from pathlib import Path


class RunsResource:
    def __init__(self, client):
        self._client = client

    def list(self) -> dict[str, Any]:
        return self._client.get("/runs/")

    def get(self, run_id: int) -> dict[str, Any]:
        return self._client.get(f"/runs/{run_id}")

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._client.post("/runs", json_body=payload)

    def cancel(self, run_id: int) -> dict[str, Any]:
        return self._client.post(f"/runs/{run_id}/cancel", json_body={})

    def retry_now(self, run_id: int) -> dict[str, Any]:
        return self._client.post(f"/runs/{run_id}/retry-now", json_body={})

    def clone_retry(self, run_id: int) -> dict[str, Any]:
        return self._client.post(f"/runs/{run_id}/clone-retry", json_body={})

    def resume(self, run_id: int) -> dict[str, Any]:
        return self._client.post(f"/runs/{run_id}/resume", json_body={})

    def manifest(self, run_id: int) -> dict[str, Any]:
        return self._client.get(f"/runs/{run_id}/manifest")

    def artifacts(self, run_id: int, base: str = "out") -> dict[str, Any]:
        return self._client.get(f"/runs/{run_id}/artifacts", params={"base": base})

    def download_manifest(self, run_id: int, output_path: str | None = None) -> str:
        content = self._client.get(f"/runs/{run_id}/manifest/download")
        filename = output_path or f"run-{run_id}-manifest.json"
        Path(filename).write_bytes(content if isinstance(content, bytes) else str(content).encode("utf-8"))
        return filename

    def download_artifacts(
        self,
        run_id: int,
        output_path: str | None = None,
        base: str = "out",
    ) -> str:
        if output_path is None:
            output_path = f"run-{run_id}-artifacts.tar.gz"

        path = self._client.download_file(
            f"/runs/{run_id}/artifacts/download-tar",
            output_path=output_path,
            params={"base": base},
        )
        return path   