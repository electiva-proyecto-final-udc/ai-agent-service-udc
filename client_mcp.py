# -*- coding: utf-8 -*-

import asyncio
import sys, io
import os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
from dotenv import load_dotenv
load_dotenv()

from mirascope import llm, BaseTool
from pydantic import Field
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# --- 1. Definición de Herramientas
class SuggestTechnician(BaseTool):
    """Sugiere un técnico activo para un mantenimiento."""
    pass

class GetAllTechnicians(BaseTool):
    """Devuelve todos los técnicos activos del sistema."""
    pass

    
# --- 2. Mapeo de Herramientas
TOOL_NAME_MAP = {
    "SuggestTechnician": "suggest_technician",
    "GetAllTechnicians": "get_all_technicians",
}

# --- 3. Función de llamada al LLM
@llm.call(
    "google",
    model="gemini-2.5-pro",
    tools=[
        SuggestTechnician,
        GetAllTechnicians,
    ],
)
def get_user_intent(query: str):
    """
    INSTRUCCIONES:
    1.  Analiza la petición del usuario.
    2.  Si la petición del usuario coincide EXACTA y EXPLÍCITAMENTE con la descripción de una de las herramientas disponibles, llama a esa herramienta.
    3.  Si la petición NO coincide con ninguna herramienta (por ejemplo, si te preguntan por canciones, el clima, o te saludan entre otros temas diferentes a tu propósito como asistente en el sistema de gestión de equipos electromecánicos en línea no estás autorizado para responder), tu ÚNICA respuesta debe ser: 
        "Lo siento, no puedo procesar esa solicitud."
    No intentes tener una conversación. No ofrezcas información que no provenga directamente de una herramienta. Tu propósito es únicamente seleccionar una herramienta o dar la respuesta de error predefinida.
    4.Si la petición trata de recomendar/sugerir técnico, llama a SuggestTechnician.
    5.Si la petición trata de listar todos los técnicos, llama a GetAllTechnicians.
    Devuelve EXCLUSIVAMENTE la llamada a herramienta en JSON (sin texto adicional).
    """
    return query

# --- 4. Lógica Principal del Cliente
async def main(prompt):
    server_params = StdioServerParameters(command=sys.executable, args=["server_mcp.py"])

    print("Cliente MCP (usando Gemini) iniciado. Escribe 'salir' para terminar.")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
                await session.initialize()
                try:
                    response = get_user_intent(prompt)
                    
                    if tool := response.tool:
                        tool_call_info = tool.tool_call
                        tool_name = tool_call_info.name
                        tool_args = tool_call_info.args

                        tool_name_on_server = TOOL_NAME_MAP.get(tool_name)
                        
                        if not tool_name_on_server:
                             print(f" Error: El LLM devolvió una herramienta desconocida: {tool_name}")
                             

                        print(f" LLM decidió llamar a la herramienta '{tool_name_on_server}' con argumentos: {tool_args}")
                        
                        result = await session.call_tool(tool_name_on_server, arguments=tool_args)

                        if result.isError:
                            print(f"Error del servidor: {result.content}")
                        elif result.structuredContent:
                            print("Respuesta del servidor:")
                            return result.structuredContent
                        else:
                            return result.content
                    else:
                        return  response.content
                except Exception as e:
                    print(f"Ha ocurrido un error inesperado: {e}")

    print("\n Cliente desconectado. ¡Adiós!")