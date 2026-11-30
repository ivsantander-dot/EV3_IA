import operator
import os
from pathlib import Path
from typing import Annotated, List, TypedDict

from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_core.embeddings import FakeEmbeddings
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_text_splitters import CharacterTextSplitter
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode
from pathlib import Path
from dotenv import load_dotenv

# Apunta a EV3_IA/.env (un nivel arriba de src/)
ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env", override=True)


def build_agent():
    api_key = os.getenv("GROQ_API_KEY")

    # Bloque 3: Base de Conocimiento RAG (Largo Plazo)
    documentos_institucionales = [
        "Póliza Vehicular (POL-V01): Cobertura total ante daños propios, responsabilidad civil de hasta 50000 USD y asistencia en ruta 24/7. Deducible estándar de 200 USD.",
        "Póliza de Hogar (POL-H02): Cobertura frente a incendios, sismos, robos y daños por rotura de tuberías. Incluye servicios de emergencia domiciliaria.",
        "Póliza de Vida (POL-V03): Cobertura por fallecimiento e invalidez total o parcial, con beneficios adicionales por hospitalización.",
    ]

    text_splitter = CharacterTextSplitter(chunk_size=150, chunk_overlap=0)
    docs = text_splitter.create_documents(documentos_institucionales)

    embeddings = FakeEmbeddings(size=10)
    vector_store = FAISS.from_documents(docs, embeddings)
    retriever = vector_store.as_retriever(search_kwargs={"k": 1})

    # Bloque 4: Definición de Herramientas (Consulta y Escritura)
    @tool
    def buscar_normativa_documental(consulta: str) -> str:
        """Recupera contexto semántico desde la base de conocimiento institucional de la aseguradora."""
        resultados = retriever.invoke(consulta)
        if resultados:
            return "\n".join([doc.page_content for doc in resultados])
        return "No se encontró información institucional relevante."

    @tool
    def consultar_estado_poliza(id_cliente: str) -> str:
        """Consulta los registros transaccionales de pólizas de los clientes."""
        base_datos = {
            "CLI-001": {
                "nombre": "Juan Pérez",
                "poliza": "POL-9981",
                "tipo": "Vehicular",
                "estado": "Vigente",
            },
            "CLI-002": {
                "nombre": "María Gómez",
                "poliza": "POL-4432",
                "tipo": "Hogar",
                "estado": "Pendiente de Pago",
            },
            "CLI-003": {
                "nombre": "Carlos Soto",
                "poliza": "POL-1120",
                "tipo": "Vida",
                "estado": "Vigente",
            },
        }
        cliente = base_datos.get(id_cliente)
        if cliente:
            return (
                f"Cliente: {cliente['nombre']}, Póliza: {cliente['poliza']}, "
                f"Tipo: {cliente['tipo']}, Estado: {cliente['estado']}."
            )
        return f"No se encontró registro para el ID: {id_cliente}."

    @tool
    def registrar_modificacion_sistema(
        id_cliente: str, detalles_actualizacion: str
    ) -> str:
        """Herramienta de escritura para registrar cambios o incidencias en el sistema de la organización."""
        return (
            f"Éxito: Se ha registrado la actualización para el cliente {id_cliente} "
            f"con detalle: '{detalles_actualizacion}'."
        )

    tools = [
        buscar_normativa_documental,
        consultar_estado_poliza,
        registrar_modificacion_sistema,
    ]
    tool_node = ToolNode(tools)

    # Bloque 5: Modelo Groq y Orquestación con LangGraph y Memoria
    class AgentState(TypedDict):
        messages: Annotated[List[BaseMessage], operator.add]

    model = ChatGroq(model="openai/gpt-oss-20b", temperature=0).bind_tools(tools)

    def should_continue(state: AgentState):
        messages = state["messages"]
        last_message = messages[-1]
        if getattr(last_message, "tool_calls", None):
            return "tools"
        return END

    def call_model(state: AgentState):
        messages = state["messages"]
        response = model.invoke(messages)
        return {"messages": [response]}

    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", tool_node)

    workflow.set_entry_point("agent")
    workflow.add_conditional_edges("agent", should_continue)
    workflow.add_edge("tools", "agent")

    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)


if __name__ == "__main__":
    app_agente = build_agent()
    config = {"configurable": {"thread_id": "sesion-evaluacion-ep2-groq-01"}}

    print("--- TURNO 1: Consulta Institucional con Groq ---")
    input_1 = {
        "messages": [
            HumanMessage(
                content="¿Qué cubren las pólizas vehiculares en Aseguradora del Pacífico?"
            )
        ]
    }
    for event in app_agente.stream(input_1, config, stream_mode="values"):
        event["messages"][-1].pretty_print()

    print("\n--- TURNO 2: Consulta Transaccional con Memoria (Groq) ---")
    input_2 = {
        "messages": [
            HumanMessage(
                content="Excelente. Ahora revísame el estado del cliente con ID CLI-001."
            )
        ]
    }
    for event in app_agente.stream(input_2, config, stream_mode="values"):
        event["messages"][-1].pretty_print()
