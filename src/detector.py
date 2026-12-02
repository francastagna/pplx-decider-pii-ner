import os
import sys
import time
from pathlib import Path
from typing import Any
import torch
from huggingface_hub import login, snapshot_download

MODEL_REGISTRY = {
    "flash": "perplexity-ai/pplx-decider-flash-v1.3",  # 4B params (~8.5 GB VRAM)
    "full": "perplexity-ai/pplx-decider-v1.3",         # 27B params (~49 GB VRAM)
}


class PIIDetector:
    """Wrapper para extracción de PII (NER) usando modelos pplx-decider v1.3."""

    def __init__(
        self,
        model_alias: str = "flash",
        device: str = "cuda",
        threshold: float = 0.5,
        hf_token: str | None = None,
    ):
        if model_alias not in MODEL_REGISTRY:
            raise ValueError(
                f"Modelo '{model_alias}' no soportado. Opciones: {list(MODEL_REGISTRY.keys())}"
            )

        self.model_alias = model_alias
        self.repo_id = MODEL_REGISTRY[model_alias]
        self.threshold = threshold

        token = hf_token or os.getenv("HF_TOKEN")
        if token:
            login(token=token, add_to_git_credential=False)

        print(f"[{self.model_alias}] Descargando/verificando checkpoint: {self.repo_id}...")
        checkpoint_path = Path(snapshot_download(self.repo_id))

        # Inyectar paquete oficial pplx_decider incluido dentro del repositorio descargado
        decider_src = str(checkpoint_path / "source" / "src")
        if decider_src not in sys.path:
            sys.path.insert(0, decider_src)

        from pplx_decider import Decider

        dtype = (
            torch.bfloat16
            if (device == "cuda" and torch.cuda.is_bf16_supported())
            else torch.float16
        )

        t0 = time.perf_counter()
        self.decider = Decider.from_pretrained(
            checkpoint_path, device=device, torch_dtype=dtype
        )
        elapsed = time.perf_counter() - t0
        print(f"[{self.model_alias}] Modelo cargado en {device} ({dtype}) en {elapsed:.2f}s.")

    def warmup(self, schema: dict[str, Any]) -> None:
        """Ejecuta una pasada inicial para cargar dinámicamente el adaptador 'locate'."""
        _ = self.detect("Texto de inicialización.", schema)

    def detect(self, text: str, schema: dict[str, Any]) -> dict[str, Any]:
        """Extrae entidades PII y devuelve spans con posiciones exactas y latencia."""
        t0 = time.perf_counter()
        response = self.decider.decide({
            "state": text,
            "questions": schema,
        })
        latency_ms = (time.perf_counter() - t0) * 1000

        entities: dict[str, list[dict[str, Any]]] = {}
        for category, answer in response.get("answers", {}).items():
            spans = [
                {
                    "text": span["text"],
                    "start": span["start"],
                    "end": span["end"],
                    "score": round(span["score"], 4),
                }
                for span in answer.get("spans", [])
                if span["score"] >= self.threshold
            ]
            if spans:
                entities[category] = spans

        return {
            "model": self.repo_id,
            "latency_ms": round(latency_ms, 2),
            "entities": entities,
        }

    def redact(self, text: str, schema: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        """Reemplaza las entidades detectadas en el texto por etiquetas [CATEGORIA]."""
        result = self.detect(text, schema)
        all_spans = []
        for category, spans in result["entities"].items():
            for s in spans:
                all_spans.append((s["start"], s["end"], f"[{category.upper()}]"))

        # Ordenar de atrás hacia adelante para no desplazar los índices al reemplazar
        all_spans.sort(key=lambda x: x[0], reverse=True)
        redacted_text = text
        for start, end, tag in all_spans:
            redacted_text = redacted_text[:start] + tag + redacted_text[end:]

        return redacted_text, result
