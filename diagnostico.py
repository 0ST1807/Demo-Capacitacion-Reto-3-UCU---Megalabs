# ============================================================
# Diagnóstico: ¿por qué tarda tanto?
# Prueba cada modelo Flash UNA sola vez, SIN reintentos ocultos,
# y muestra cuánto tardó o qué error dio.
# ============================================================

import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(Path(__file__).parent / ".env")
cliente = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(attempts=1),  # 1 intento = sin reintentos
        timeout=60_000,  # máximo 60 segundos de espera
    ),
)

# 1) Qué modelos Flash puedo usar con mi key (salteo los de imagen, audio, etc.)
descartar = ["image", "tts", "live", "audio", "embedding", "native"]
flash = []
for modelo in cliente.models.list():
    nombre = modelo.name.replace("models/", "")
    if "flash" in nombre and not any(d in nombre for d in descartar):
        flash.append(nombre)

print("Modelos Flash disponibles:")
for nombre in flash:
    print("  -", nombre)

# 2) Probar cada uno con una pregunta mínima
print("\nProbando cada modelo (1 intento, sin reintentos):")
for nombre in flash:
    inicio = time.time()
    try:
        cliente.models.generate_content(model=nombre, contents="Respondé solo: ok")
        print(f"  OK     {nombre:35s} {time.time() - inicio:5.1f} s")
    except Exception as error:
        print(f"  ERROR  {nombre:35s} {time.time() - inicio:5.1f} s  -> {str(error)[:80]}")
