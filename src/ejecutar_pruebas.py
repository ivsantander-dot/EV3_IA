from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent))

from agente_ep2 import build_agent
from observabilidad import RUTA_LOGS, ejecutar_con_metricas

# Limpia el log anterior antes de correr las pruebas
if RUTA_LOGS.exists():
    RUTA_LOGS.unlink()

app_agente = build_agent()

pruebas = [
    ("¿Qué cubren las pólizas vehiculares en Aseguradora del Pacífico?", "hilo-1", "RAG_1", "rag"),
    ("poliza vehicular cobertura deducible asistencia ruta", "hilo-2", "RAG_2_ruido", "rag"),
    ("¿Qué cubren las pólizas vehiculares en Aseguradora del Pacífico?", "hilo-3", "RAG_3_repetida", "rag"),
    ("Revísame el estado del cliente con ID CLI-001.", "hilo-4", "TX_1_cli001", "consulta"),
    ("consulta el estado del cliente CLI-002", "hilo-5", "TX_2_cli002", "consulta"),
    ("Revisa el estado del cliente CLI-999.", "hilo-6", "BORDE_1_id_malo", "borde"),
    ("Quiero hacer un cambio pero no te digo cual", "hilo-7", "BORDE_2_ambiguo", "borde"),
    ("Registra para el cliente CLI-001: Solicitud de revisión de deducible.", "hilo-8", "ESC_1_registro", "escritura"),
]

for pregunta, hilo, escenario, tipo in pruebas:
    resultado = ejecutar_con_metricas(app_agente, pregunta, hilo, escenario, tipo)
    print(
        f"{resultado['escenario']} | estado: {resultado['estado']} | "
        f"latencia: {resultado['latencia_ms']} ms | precision: {resultado['precision']} | "
        f"tools: {resultado['herramientas']}"
    )