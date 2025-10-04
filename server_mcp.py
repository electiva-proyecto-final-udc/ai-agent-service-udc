# -*- coding: utf-8 -*-

import asyncio
import os
import sys, io
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import AsyncIterator, List, Optional, Dict, Any
from datetime import datetime

import asyncpg
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP, Context


sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
# --- 1. Modelos de Datos (Pydantic) para Salida Estructurada ---
# Reflejan la estructura de tablas de la base de datos.
class Technician(BaseModel):
    id: str
    name: str
    role: str
    isActive: bool

class TechnicianSuggestion(BaseModel):
    suggested_technician: Technician
    reason: str
    message: str

class TechnicianList(BaseModel):
    technicians: list[Technician]
    reason: str
    message: str

# --- 2. Contexto y Ciclo de Vida del Servidor con PostgreSQL ---
# Esto gestiona el "pool" de conexiones a la base de datos.
@dataclass
class AppContext:
    db_pool: asyncpg.Pool

@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:
    print("Conectando a la base de datos PostgreSQL...")
    try:
        pool = await asyncpg.create_pool(
            user="postgres",
            password="camila6124",
            database="users_service",
            host="localhost",
        )
        print("Pool de conexiones a PostgreSQL creado.")
        yield AppContext(db_pool=pool)
    finally:
        if 'pool' in locals() and pool:
            await pool.close()
            print("🔌 Pool de conexiones a PostgreSQL cerrado.")

# --- 3. Creación del Servidor MCP ---
mcp = FastMCP("proyecto agente IA", lifespan=app_lifespan)

# --- 4. Definición de Herramientas para Transacciones Bancarias ---
# Cada herramienta usa el pool de conexiones para interactuar con la DB.

@mcp.tool()
async def suggest_technician(ctx: Context) -> TechnicianSuggestion:
    """
    Sugiere un técnico activo para asignar a un mantenimiento.

    """
    query = """
        SELECT id, name, role, "isActive"
        FROM user_data_view
        WHERE role = 'TECHNICIAN' AND "isActive" = true
        LIMIT 1;
    """

    async with ctx.data.db_pool.acquire() as conn:
       row = await conn.fetchrow(query)
       if not row:
           raise ValueError("No hay técnicos activos disponibles.")
       
       tech = Technician(
           id=row['id'],
           name=row['name'],
           role=row['role'],
           isActive=row['isActive']
       )

       return TechnicianSuggestion(
           suggested_technician=tech,
           reason="Técnico activo disponible",
           message=f"Técnico {tech.name} (ID: {tech.id}) sugerido para el mantenimiento."
       )

@mcp.tool()
async def get_all_technicians(ctx: Context) -> TechnicianList:
    """
    Devuelve todos los técnicos activos (role = 'TECHNICIAN', isActive = true).
    """
    query = """
        SELECT id, name, role, "isActive"
        FROM user_data_view
        WHERE role = 'TECHNICIAN' AND "isActive" = true
        ORDER BY name;
    """

    async with ctx.data.db_pool.acquire() as conn:
        rows = await conn.fetch(query)
        if not rows:
            raise ValueError("No hay técnicos activos disponibles.")
       
        techs = [
            Technician(
                id=row['id'],
                name=row['name'],
                role=row['role'],
                isActive=row['isActive']
            )
            for row in rows
        ]

        return TechnicianList(
            technicians=techs,
            reason="Lista de técnicos activos disponibles.",
            message=f"Se encontraron {len(techs)} técnicos activos en el sistema."
        )

# --- 5. Ejecución del Servidor ---
if __name__ == "__main__":
    print(" Iniciando servidor MCP con conexión a PostgreSQL...")
    mcp.run()