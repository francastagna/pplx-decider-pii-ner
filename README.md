# PII NER & Redaction con `pplx-decider-v1.3`

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/francastagna/pplx-decider-pii-ner/blob/main/notebooks/demo_colab.ipynb)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

Pipeline modular en Python para extracción contextual de datos personales (**PII / NER**) y anonimización de texto utilizando los modelos open-source de decisión de Perplexity:
* **`pplx-decider-flash-v1.3` (4B):** Optimizado para baja latencia en GPUs medianas (~8.5 GB VRAM, compatible con T4 gratuita de Google Colab).
* **`pplx-decider-v1.3` (27B):** Máxima precisión contextual para documentos complejos (~49 GB VRAM).

## Características
* **Extracción guiada por instrucciones (`locate`):** Permite distinguir datos sensibles reales frente a falsos positivos (ej. diferenciar un DNI de un número de ticket o factura) sin reentrenar el modelo.
* **Anonimización automática (`redact`):** Reemplaza los spans detectados por etiquetas limpias (`[PERSONA]`, `[DOCUMENTO_ID]`, etc.).
* **Benchmark parametrizable:** Permite comparar `--model flash`, `--model full` o `--model both` desde CLI.

## Requisitos previos
1. Cuenta en Hugging Face y aceptar los términos del repositorio [`perplexity-ai/pplx-decider-flash-v1.3`](https://huggingface.co/perplexity-ai/pplx-decider-flash-v1.3).
2. GPU con soporte CUDA (`>= 12 GB VRAM` para `flash`, `>= 60 GB VRAM` para `full`).

## Instalación y uso

```bash
git clone https://github.com/francastagna/pplx-decider-pii-ner.git
cd pplx-decider-pii-ner
pip install -r requirements.txt

cp .env.example .env
# Edita .env y agrega tu HF_TOKEN

# Ejecutar con Flash (4B)
python run_eval.py --model flash --threshold 0.5

# Ejecutar con Full (27B) o comparar ambos
python run_eval.py --model full --threshold 0.5
python run_eval.py --model both
```

## Atribución y Licencia
Este proyecto se distribuye bajo licencia **Apache 2.0** y utiliza los pesos open-source [`pplx-decider-v1.3`](https://huggingface.co/perplexity-ai/pplx-decider-v1.3) publicados por Perplexity AI bajo licencia Apache 2.0.
