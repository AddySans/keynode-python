from __future__ import annotations
from typing import Any, Optional


class InferenceResource:
    """Manage inference endpoints."""

    def __init__(self, client):
        self._client = client

    # ── Create ────────────────────────────────────────────────────

    def create_catalog(
        self,
        name: str,
        model_id: str,
        *,
        gpu_qty: int | None = None,
        memory_gb: int | None = None,
        min_vram_gb: int | None = None,
        region_pref: str = "any",
        idle_timeout_minutes: int = 120,
        max_spend_eur: float | None = None,
    ) -> dict[str, Any]:
        """Deploy a model from the KeyNode catalog."""
        body: dict[str, Any] = {
            "name": name,
            "source_type": "catalog",
            "model_id": model_id,
            "region_pref": region_pref,
            "idle_timeout_minutes": idle_timeout_minutes,
        }
        if gpu_qty is not None:
            body["gpu_qty"] = gpu_qty
        if memory_gb is not None:
            body["memory_gb"] = memory_gb
        if min_vram_gb is not None:
            body["min_vram_gb"] = min_vram_gb
        if max_spend_eur is not None:
            body["max_spend_eur"] = max_spend_eur
        return self._client.post("/inference/create-inference", json_body=body)

    def create_hf(
        self,
        name: str,
        hf_model_id: str,
        *,
        gpu_qty: int = 1,
        memory_gb: int = 16,
        min_vram_gb: int | None = None,
        hf_token: str | None = None,
        region_pref: str = "any",
        idle_timeout_minutes: int = 120,
        max_spend_eur: float | None = None,
    ) -> dict[str, Any]:
        """Deploy any HuggingFace model."""
        body: dict[str, Any] = {
            "name": name,
            "source_type": "huggingface",
            "hf_model_id": hf_model_id,
            "gpu_qty": gpu_qty,
            "memory_gb": memory_gb,
            "region_pref": region_pref,
            "idle_timeout_minutes": idle_timeout_minutes,
        }
        if min_vram_gb is not None:
            body["min_vram_gb"] = min_vram_gb
        if hf_token is not None:
            body["hf_token"] = hf_token
        if max_spend_eur is not None:
            body["max_spend_eur"] = max_spend_eur
        return self._client.post("/inference/create-inference", json_body=body)

    def deploy_from_run(
        self,
        name: str,
        run_id: int,
        *,
        gpu_qty: int | None = None,
        memory_gb: int | None = None,
        min_vram_gb: int | None = None,
        region_pref: str = "any",
        idle_timeout_minutes: int = 120,
        max_spend_eur: float | None = None,
    ) -> dict[str, Any]:
        """Deploy a fine-tuned model from a completed training run."""
        body: dict[str, Any] = {
            "name": name,
            "source_type": "fine_tune",
            "source_run_id": run_id,
            "region_pref": region_pref,
            "idle_timeout_minutes": idle_timeout_minutes,
        }
        if gpu_qty is not None:
            body["gpu_qty"] = gpu_qty
        if memory_gb is not None:
            body["memory_gb"] = memory_gb
        if min_vram_gb is not None:
            body["min_vram_gb"] = min_vram_gb
        if max_spend_eur is not None:
            body["max_spend_eur"] = max_spend_eur
        return self._client.post("/inference/create-inference", json_body=body)

    # keep backwards compat
    def create(
        self,
        name: str,
        model_id: str,
        *,
        gpu_qty: int = 1,
        memory_gb: int = 16,
        region_pref: str = "any",
    ) -> dict[str, Any]:
        """Create inference endpoint (catalog model). Use create_hf() or deploy_from_run() for other sources."""
        return self.create_catalog(
            name, model_id, gpu_qty=gpu_qty, memory_gb=memory_gb, region_pref=region_pref
        )

    # ── Read / List ───────────────────────────────────────────────

    def list(self) -> list[dict[str, Any]]:
        return self._client.get("/inference/list")

    def get(self, endpoint_id: int) -> dict[str, Any]:
        return self._client.get(f"/inference/{endpoint_id}")

    def models(self) -> list[dict[str, Any]]:
        return self._client.get("/inference/models")

    def deployable_runs(self) -> list[dict[str, Any]]:
        """List completed training runs that can be deployed as inference endpoints."""
        return self._client.get("/inference/deployable-runs")

    # ── Actions ───────────────────────────────────────────────────

    def suspend(self, endpoint_id: int) -> dict[str, Any]:
        return self._client.post(f"/inference/{endpoint_id}/suspend")
    
    def resume(self, endpoint_id: int) -> dict[str, Any]:
        return self._client.post(f"/inference/{endpoint_id}/resume")

    def delete(self, endpoint_id: int) -> dict[str, Any]:
        return self._client.delete(f"/inference/{endpoint_id}")

    def update_spend_cap(self, endpoint_id: int, max_spend_eur: float) -> dict[str, Any]:
        """Update the spend cap for an endpoint."""
        return self._client.patch(
            f"/inference/{endpoint_id}/spend-cap",
            json_body={"max_spend_eur": max_spend_eur},
        )

    def rotate_api_key(self, endpoint_id: int) -> dict[str, Any]:
        """Rotate the API key for an inference endpoint."""
        return self._client.post(f"/inference/{endpoint_id}/rotate-api-key")

    # ── Observability ────────────────────────────────────────────

    def logs(self, endpoint_id: int, *, tail: int = 200) -> dict[str, Any]:
        """Get recent logs for an inference endpoint."""
        return self._client.get(
            f"/inference/{endpoint_id}/logs",
            params={"tail": tail, "follow": 0},
        )

    def analytics(self, endpoint_id: int, *, period: str = "24h") -> dict[str, Any]:
        """Get analytics for an inference endpoint."""
        return self._client.get(
            f"/inference/{endpoint_id}/analytics",
            params={"period": period},
        )
