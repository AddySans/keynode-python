from __future__ import annotations
from typing import Any, Optional


class ModelsResource:
    """Manage private model registry."""

    def __init__(self, client):
        self._client = client

    # ── List / Get ────────────────────────────────────────────────

    def list(self) -> list[dict[str, Any]]:
        """List all registered models."""
        return self._client.get("/models")

    def get(self, model_id: int) -> dict[str, Any]:
        """Get a registered model by ID."""
        return self._client.get(f"/models/{model_id}")

    # ── Upload ───────────────────────────────────────────────────

    def upload(
        self,
        file_path: str,
        artifact_kind: str = "lora_adapter",
        *,
        base_model: str | None = None,
        source_run_id: int | None = None,
    ) -> dict[str, Any]:
        """Upload a model artifact (.tar.gz) to the registry with encryption."""
        data: dict[str, Any] = {"artifact_kind": artifact_kind}
        if base_model is not None:
            data["base_model"] = base_model
        if source_run_id is not None:
            data["source_run_id"] = str(source_run_id)

        with open(file_path, "rb") as f:
            files = {"file": (file_path.split("/")[-1].split("\\")[-1], f, "application/gzip")}
            return self._client.post_multipart("/models/upload", data=data, files=files)

    # ── Register ─────────────────────────────────────────────────

    def register(
        self,
        name: str,
        *,
        source_run_id: int | None = None,
        artifact_id: int | None = None,
        artifact_kind: str = "lora_adapter",
        base_model: str | None = None,
        hf_token_secret_name: str | None = None,
        serving_engine: str = "vllm",
        modality: str = "text",
        quantization: str | None = None,
        trust_remote_code: bool = False,
        artifact_object: str | None = None,
        metadata: dict | None = None,
    ) -> dict[str, Any]:
        """Register a model in the registry."""
        body: dict[str, Any] = {
            "name": name,
            "artifact_kind": artifact_kind,
            "serving_engine": serving_engine,
            "modality": modality,
            "trust_remote_code": trust_remote_code,
        }
        if source_run_id is not None:
            body["source_run_id"] = source_run_id
        if artifact_id is not None:
            body["artifact_id"] = artifact_id
        if base_model is not None:
            body["base_model"] = base_model
        if hf_token_secret_name is not None:
            body["hf_token_secret_name"] = hf_token_secret_name
        if quantization is not None:
            body["quantization"] = quantization
        if artifact_object is not None:
            body["artifact_object"] = artifact_object
        if metadata is not None:
            body["metadata"] = metadata
        return self._client.post("/models/register", json_body=body)

    # ── Deploy ───────────────────────────────────────────────────

    def deploy(
        self,
        model_id: int,
        *,
        name: str = "my-inference-api",
        gpu_qty: int = 1,
        memory_gb: int = 8,
        min_vram_gb: int = 4,
        region_pref: str = "any",
        idle_timeout_minutes: int = 120,
    ) -> dict[str, Any]:
        """Deploy a registered model as an inference endpoint."""
        body: dict[str, Any] = {
            "name": name,
            "gpu_qty": gpu_qty,
            "memory_gb": memory_gb,
            "min_vram_gb": min_vram_gb,
            "region_pref": region_pref,
            "idle_timeout_minutes": idle_timeout_minutes,
        }
        return self._client.post(f"/models/{model_id}/deploy", json_body=body)

    # ── Delete ───────────────────────────────────────────────────

    def delete(self, model_id: int) -> dict[str, Any]:
        """Delete a registered model (soft delete)."""
        return self._client.delete(f"/models/{model_id}")
