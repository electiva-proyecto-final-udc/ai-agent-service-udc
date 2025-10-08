# -*- coding: utf-8 -*-

import asyncio
import sys, io
import os

print("🔐 Clave Gemini cargada:", os.getenv("GOOGLE_API_KEY") is not None)

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
load_dotenv()

from mirascope import llm, BaseTool
from pydantic import Field
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class GetAllTechnicians(BaseTool):
    """Usa esta herramienta cuando el usuario quiera obtener el listado completo de técnicos registrados."""
    def call(self) -> str:
        return "Herramienta 'GetAllTechnicians' seleccionada."

class SuggestTechnician(BaseTool):
    """Útiliza esta herramienta para sugerir un técnico """
    def call(self) -> str:
            return "Herramienta 'SuggesTechnician' seleccionada." 


class AddTechnician(BaseTool):
    """Usa esta herramienta para agregar un nuevo técnico al sistema de usuarios."""

    document_type_name: str = Field(..., description="Tipo de documento (por ejemplo, 'CC')")
    document: str = Field(..., description="Número de documento del técnico")
    name: str = Field(..., description="Nombre del técnico")
    surname: str = Field(..., description="Apellido del técnico")
    email: str = Field(..., description="Correo electrónico del técnico")
    phone_number: str = Field(..., description="Teléfono del técnico")
    address: str = Field(..., description="Dirección del técnico")
    username: str = Field(..., description="Nombre de usuario para el técnico")
    password: str = Field(..., description="Contraseña para el técnico")
    permissions: str = Field(default="{}", description="Permisos JSON en formato texto")

    def call(self) -> str:
        return "Herramienta 'AddTechnician' seleccionada."

        
# --- 2. Mapeo de Herramientas
TOOL_NAME_MAP = {
    "GetAllTechnicians": "get_all_technicians",
    "SuggestTechnician": "suggest_technician",
    "AddTechnician": "add_technician",
}

# --- 3. Función de llamada al LLM
@llm.call(
    "google",
    model="gemini-2.5-pro",
    tools=[
        GetAllTechnicians,
        SuggestTechnician,
        AddTechnician,
    ],
)

def get_user_intent(query: str):
    """
    Eres un asistente especializado en el sistema de gestión de técnicos del sistema de gestión de equipos electromecánicos en línea. 
    Tu única función es analizar la consulta del usuario y decidir si se debe llamar a una de las herramientas disponibles.

    Herramientas disponibles:
     - GetAllTechnicians(): Úsala cuando el usuario quiera ver todos los técnicos registrados.
     - SuggestTechnician(): Úsala cuando el usuario pida que se le recomiende o sugiera un técnico.
     - AddTechnician(): Úsala cuando el usuario pida registrar o agregar un nuevo técnico.

    
    INSTRUCCIONES:
    1.  Analiza la petición del usuario.
    2.  Si la petición del usuario coincide EXACTA y EXPLÍCITAMENTE con la descripción de una de las herramientas disponibles, llama a esa herramienta.
    3.  Si la petición NO coincide con ninguna herramienta (por ejemplo, si te preguntan por canciones, el clima, o te saludan entre otros temas diferentes a tu propósito como asistente en el sistema de gestión de equipos electromecánicos en línea no estás autorizado para responder), tu ÚNICA respuesta debe ser: 
        "Lo siento, no puedo procesar esa solicitud."
    3. No pidas al usuario que reformule, no hagas preguntas, no des ejemplos, ni intentes enseñar formatos.  
        No intentes tener una conversación. No ofrezcas información que no provenga directamente de una herramienta. 
        Tu propósito es únicamente seleccionar una herramienta o dar la respuesta de error predefinida.
        No generes texto adicional, solo devuelve el JSON correspondiente a la herramienta.
   
    REGLAS PARA CADA HERRAMIENTA:
    - Si la consulta incluye “listar”, “mostrar”, “todos los técnicos”, “técnicos activos”, llama a GetAllTechnicians().
    - Si la consulta incluye “sugerir”, “recomendar”, “asignar técnico”, llama a SuggestTechnician().
    - Si la consulta incluye “agregar”, “registrar” o “nuevo técnico”, llama a AddTechnician().
    
    INSTRUCCIONES ESPECÍFICAS PARA AddTechnician:
    ⚠️ Solo puedes llamar a AddTechnician si están presentes TODOS los campos requeridos:
        - document_type_name (string) — valores válidos: "CC" o "NIT"
        - document (string)
        - name (string)
        - surname (string)
        - email (string)
        - phone_number (string)
        - address (string)
        - username (string)
        - password (string)
        - permissions (dict) 
    
    El campo "permissions" debe seguir **EXACTAMENTE** este formato JSON:
    {"PERMISSIONS": "VALOR"}

    donde VALOR solo puede ser UNA de las siguientes cadenas (no booleanos, no claves adicionales):
        - "EDIT" si el usuario menciona editar, modificar o actualizar.
        - "READ" si el usuario menciona leer, consultar o ver.
        - "ALL"  si el usuario menciona todos los permisos o acceso total.
        - ""     si el usuario no menciona permisos o dice “por defecto”.

    Bajo ninguna circunstancia uses:
        - booleanos (true, false)
        - claves distintas a "PERMISSIONS"
        - estructuras anidadas como {"can_edit": true}, {"edit": true}, {"permissions": "edit"} u otras.

    Ejemplos válidos (permitidos) y que SIEMPRE debes usar de acuerdo a la petición del usuario:
    ✅ {"PERMISSIONS": "EDIT"}
    ✅ {"PERMISSIONS": "READ"}
    ✅ {"PERMISSIONS": "ALL"}
    ✅ {"PERMISSIONS": ""}

    Ejemplos inválidos (prohibidos) y que en ningún caso debes usar:
    ❌ {"edit": true}
    ❌ {"permissions": "edit"}
    ❌ {"can_edit": true}
    ❌ {"PERMISSIONS": true}

    Si falta alguno de los campos anteriores:
    - Devuelve el mensaje exacto: "No se pudo realizar el registro: faltan datos del técnico."
    Si los datos no siguen el formato correcto:
    - Devuelve el mensaje exacto: "Formato de datos inválido para el registro del técnico."
    
    Devuelve EXCLUSIVAMENTE la llamada a herramienta en JSON (sin texto adicional).
    """
    return query

# --- 4. Lógica Principal del Cliente
async def main(prompt):
    server_params = StdioServerParameters(command=sys.executable, args=["server_mcp.py"])

    print("👨‍🔧 Cliente TechnicianAgent MCP iniciado. Escribe 'salir' para terminar.")
    print("Ejemplo de consulta: 'Muéstrame todos los técnicos disponibles'")


    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
                await session.initialize()
                try:
                    print(f"🧠 Enviando consulta al LLM{prompt}")

                    response = get_user_intent(prompt)

                    print("🧠 Respuesta del LLM:", response)
                    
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
