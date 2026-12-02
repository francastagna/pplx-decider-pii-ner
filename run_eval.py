import argparse
import gc
import json
import torch
from dotenv import load_dotenv
from config.pii_schema import PII_SCHEMA
from src.detector import PIIDetector

# Datos 100% sintéticos para pruebas públicas
SYNTHETIC_CASES = [
    (
        "Hola, soy Lucía Fernández, DNI 38.451.902. Les escribo por el reclamo #45901234. "
        "Mi correo es lucia.fernandez@ejemplo.com y mi celular +54 9 11 5892-3310. "
        "Les paso mi alias lucia.fer.mp o el CBU 0000003100045891234567 para el reintegro."
    ),
    (
        "Te atendió Carlos (soporte técnico). El código interno de seguimiento es 30714589214 "
        "y el caso quedó cerrado sin modificaciones."
    ),
]


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Detección y anonimización PII con pplx-decider v1.3")
    parser.add_argument(
        "--model",
        type=str,
        choices=["flash", "full", "both"],
        default="flash",
        help="Versión del modelo: 'flash' (4B), 'full' (27B) o 'both'",
    )
    parser.add_argument("--device", type=str, default="cuda", help="Dispositivo: cuda / cpu")
    parser.add_argument("--threshold", type=float, default=0.5, help="Umbral de confianza (0.0 - 1.0)")
    args = parser.parse_args()

    models = ["flash", "full"] if args.model == "both" else [args.model]

    for alias in models:
        detector = PIIDetector(model_alias=alias, device=args.device, threshold=args.threshold)
        detector.warmup(PII_SCHEMA)

        print(f"\n{'='*65}\nEVALUACIÓN: {alias.upper()}\n{'='*65}")
        for idx, text in enumerate(SYNTHETIC_CASES, 1):
            redacted, info = detector.redact(text, PII_SCHEMA)
            print(f"\n--- Caso #{idx} | Latencia: {info['latency_ms']} ms ---")
            print(f"Texto anonimizado:\n  {redacted}")
            print("Entidades detectadas:")
            print(json.dumps(info["entities"], indent=2, ensure_ascii=False))

        del detector
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
