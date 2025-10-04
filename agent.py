import asyncio
import sys
import json
from typing import Dict, Any

from mirascope import llm, BaseTool
from pydantic import Field, ValidationError
from mcp import ClientSession

# --- 1. Definición de Herramientas ---


# --- 2. Mapeos de Herramientas ---
TOOL_MAP = {
    
}
TOOL_NAME_TO_CLASS_MAP = {cls.__name__: cls for cls in TOOL_MAP.keys()}

# --- 3. Función de llamada al LLM ---
@llm.call(
    "ollama",
    model="mistral",
    tools=[
    
    ],
)
def get_user_intent(query: str):
    """
    Tu única función es convertir la solicitud del usuario en una llamada a herramienta en formato JSON.
    Responde ÚNICAMENTE con el objeto JSON de la llamada a la herramienta.
    NO incluyas explicaciones, texto adicional, ni formato markdown como ```.

    Solicitud del usuario: "{query}"
    """
    return query

# --- 4. Función Principal de Procesamiento ---
async def process_query(prompt: str, session: ClientSession) -> Dict[str, Any]:
    """
    Toma un prompt, lo procesa con el LLM, llama a la herramienta MCP y devuelve el resultado.
    """
    tool_to_call = None
    try:
        response = get_user_intent(prompt)
        
        if response.tool:
            tool_to_call = response.tool
        
        elif response.content:
            try:
                json_str = response.content.strip()
                if json_str.startswith('["name":'):
                    json_str = '[{' + json_str[1:]
                tool_data = json.loads(json_str)
                if isinstance(tool_data, list) and tool_data:
                    tool_info = tool_data[0]
                    tool_name = tool_info.get("name")
                    tool_args = tool_info.get("arguments", {})
                    if tool_name in TOOL_NAME_TO_CLASS_MAP:
                        tool_class = TOOL_NAME_TO_CLASS_MAP[tool_name]
                        tool_to_call = tool_class(**tool_args)
            except (json.JSONDecodeError, ValidationError, KeyError, IndexError):
                pass

        if tool_to_call:
            tool_name_on_server = TOOL_MAP.get(type(tool_to_call))
            tool_args = {k: v for k, v in tool_to_call.model_dump().items() if v is not None}
            
            print(f"🧠 LLM -> Herramienta: '{tool_name_on_server}', Args: {tool_args}")
            
            result = await session.call_tool(tool_name_on_server, arguments=tool_args)

            if result.isError:
                return {"status": "error", "message": f"Error del servidor: {result.content}"}
            else:
                return {"status": "success", "data": result.structuredContent or result.content}
        else:
            return {"status": "no_tool", "message": f"No se pudo determinar una herramienta. Respuesta del LLM: {response.content}"}

    except Exception as e:
        print(f"Ha ocurrido un error inesperado en el agente: {e}")
        return {"status": "error", "message": f"Error interno del agente: {str(e)}"}

