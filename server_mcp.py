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
            password="password",
            database="agenteia",
            host="localhost",
        )
        print("Pool de conexiones a PostgreSQL creado.")
        yield AppContext(db_pool=pool)
    finally:
        if 'pool' in locals() and pool:
            await pool.close()
            print("🔌 Pool de conexiones a PostgreSQL cerrado.")

# --- 3. Creación del Servidor MCP ---
mcp = FastMCP("proyecto", lifespan=app_lifespan)

# --- 4. Definición de Herramientas para Transacciones Bancarias ---
# Cada herramienta usa el pool de conexiones para interactuar con la DB.
        
# --- 5. Ejecución del Servidor ---
if __name__ == "__main__":
    print(" Iniciando servidor MCP con conexión a PostgreSQL...")
    mcp.run()