# ============================================================
# Mini-bot de RRHH - Demo Capacitación (Reto Megalabs - Diciembre 2026)
# Datos Inventados - Empresa Ficticia S.A.
# ============================================================

import os                           #sirve para leer la API key del archivo .env
import time                         #sirve para medir cuánto tarda el modelo en responder
from pathlib import Path            #lo usamos para enrutar archivos
from dotenv import load_dotenv      #sirve para leer la API key del archivo .env
from google import genai            #sirve para conectarse al modelo de Gemini
from google.genai import types      #sirve para configurar la conexión al modelo

CARPETA = Path(__file__).parent  # la carpeta donde está este archivo


# --- BLOQUE 1: Conectarse al modelo ---------------------------
# Lee la API key del archivo .env
load_dotenv(CARPETA / ".env")
cliente = genai.Client(api_key=os.getenv("GEMINI_API_KEY")) #conección al modelo de Gemini
MODELO = os.getenv("MODELO", "gemini-3.5-flash-lite")       #uso modelo luego de ver metricas de AI Studio
# Cuánto "piensa" el modelo antes de responder: low, medium, high
# Usamos low ya que es una demo sencilla y queremos que responda rápido.
PENSAMIENTO = os.getenv("PENSAMIENTO", "low")


# --- BLOQUE 2: Cargar las guías -------------------------------
# Junta las 3 guías en un solo texto, cada una con su nombre
# (el nombre es lo que después el bot cita como "Fuente").
def cargar_guias():
    texto = ""         
    for archivo in sorted((CARPETA / "guias").glob("*.txt")):
        texto += f"\n=== {archivo.stem} ===\n"    #aca pone el nombre de la guia
        texto += archivo.read_text(encoding="utf-8")
    return texto


# --- BLOQUE 3: Las instrucciones (system prompt) --------------
# Son las "reglas de comportamiento" del bot + las guías.
INSTRUCCIONES = f"""Sos el asistente de RRHH de Empresa Ficticia S.A.

Reglas:
1. Solo si el mensaje es únicamente un saludo, saludá y contá que podés ayudar con
   licencias, vacaciones y Workday. En el resto de los casos, NO saludes: respondé directo.
2. Respondé SOLO con la información de las guías de abajo. No inventes nada.
3. Al final de cada respuesta escribí: "Fuente: <guías que usaste>".
   Si usaste más de una guía, nombralas todas separadas por coma.
4. Si la pregunta trae un dato equivocado (por ejemplo, una cantidad de días distinta
   a la de las guías), corregilo amablemente con el dato correcto de las guías y respondé.
5. Si la respuesta no está en las guías, respondé exactamente:
   "No tengo esa información en las guías. Te derivo a P&C: rrhh@empresa-ficticia.com"
6. Respondé en español, en pocas líneas.

GUÍAS:
{cargar_guias()}"""


# --- BLOQUE 4: Preguntarle al modelo --------------------------
# Manda la pregunta + las instrucciones y devuelve el texto de la respuesta.
def preguntar(pregunta):
    respuesta = cliente.models.generate_content(
        model=MODELO,
        contents=pregunta,
        config=types.GenerateContentConfig(
            system_instruction=INSTRUCCIONES,
            temperature=0,  # 0 = respuestas lo más estables posible, sin "creatividad"
            thinking_config=types.ThinkingConfig(thinking_level=PENSAMIENTO),
        ),
    )
    return respuesta.text


# --- BLOQUE 5: El chat en la terminal -------------------------
if __name__ == "__main__":
    print("Mini-bot RRHH (demo). Escribí 'salir' para terminar.\n")
    while True:
        pregunta = input("ST: ")
        if pregunta.strip().lower() == "salir":
            break
        inicio = time.time()  # cronómetro que determina tiempo de respuesta 
        try:
            respuesta = preguntar(pregunta)
        except Exception as error:
            # Si algo falla (key, modelo, límite de uso), avisa y sigue el chat
            print("Bot: [error]", error, "\n")
            continue
        segundos = time.time() - inicio  # cronómetro: para
        print("Bot:", respuesta)
        print(f"(tardó {segundos:.1f} s)\n")
