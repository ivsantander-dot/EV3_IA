from datetime import datetime
import json
from pathlib import Path
import time
import tracemalloc

from langchain_core.messages import HumanMessage

ROOT_DIR = Path(__file__).resolve().parent.parent
RUTA_LOGS = ROOT_DIR / "logs" / "observability_traces.jsonl"


def ocultar_datos_sensibles(texto):
    for palabra in ["CLI-001", "CLI-002", "CLI-003", "POL-9981", "POL-4432", "POL-1120"]:
        texto = texto.replace(palabra, "[DATO_OCULTO]")
    return texto


def ejecutar_con_metricas(app_agente, pregunta, thread_id, escenario, tipo_escenario):
    RUTA_LOGS.parent.mkdir(parents=True, exist_ok=True)

    tracemalloc.start()
    inicio = time.time()
    estado = "ok"
    error_texto = ""
    herramientas_usadas = []
    respuesta_final = ""
    pasos = 0

    config = {"configurable": {"thread_id": thread_id}}
    entrada = {"messages": [HumanMessage(content=pregunta)]}

    try:
        for evento in app_agente.stream(entrada, config, stream_mode="values"):
            pasos = pasos + 1
            ultimo_mensaje = evento["messages"][-1]

            if getattr(ultimo_mensaje, "tool_calls", None):
                for llamada in ultimo_mensaje.tool_calls:
                    herramientas_usadas.append(llamada.get("name", "herramienta"))

            if getattr(ultimo_mensaje, "content", None):
                respuesta_final = str(ultimo_mensaje.content)
    except Exception as e:
        estado = "error"
        error_texto = str(e)
        respuesta_final = "Ocurrio un error al ejecutar el agente."

    fin = time.time()
    _, memoria_pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    latencia_ms = round((fin - inicio) * 1000, 2)
    memoria_kb = round(memoria_pico_bytes / 1024, 2)
    tokens_aprox = int((len(pregunta.split()) + len(respuesta_final.split())) * 1.3)

    precision = 0
    if tipo_escenario == "rag" and "buscar_normativa_documental" in herramientas_usadas:
        precision = 1
    elif tipo_escenario == "consulta" and "consultar_estado_poliza" in herramientas_usadas:
        precision = 1
    elif tipo_escenario == "escritura" and "registrar_modificacion_sistema" in herramientas_usadas:
        precision = 1
    elif tipo_escenario == "borde" and len(respuesta_final.strip()) > 0:
        precision = 1

    registro = {
        "fecha": datetime.now().isoformat(),
        "thread_id": thread_id,
        "escenario": escenario,
        "tipo_escenario": tipo_escenario,
        "estado": estado,
        "error": error_texto,
        "latencia_ms": latencia_ms,
        "memoria_kb": memoria_kb,
        "pasos": pasos,
        "herramientas": herramientas_usadas,
        "tokens_aprox": tokens_aprox,
        "precision": precision,
        "pregunta_segura": ocultar_datos_sensibles(pregunta),
        "respuesta_segura": ocultar_datos_sensibles(respuesta_final[:300]),
    }

    with open(RUTA_LOGS, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")

    return registro