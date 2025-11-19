# -*- coding: utf-8 -*-

import asyncio
import os
import sys, io
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import AsyncIterator, List, Dict, Any
import uuid, json
from datetime import datetime
import bcrypt

import asyncpg
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP, Context

sys.stdout.reconfigure(encoding="utf-8")

print("🟢 El servidor MCP está iniciando...")

# --- 1. Modelos de Datos (Pydantic) para Salida Estructurada ---
# Reflejan la estructura de tablas de la base de datos.

class Technician(BaseModel):
    id: str
    name: str
    surname: str
    email: str
    phone_number: str
    address: str
    role: str
    isactive: bool

def hash_password(password: str) -> str:
    """
    Genera un hash compatible con bcrypt (igual que en Go).
    """
    salt = bcrypt.gensalt(rounds=10)  # bcrypt.DefaultCost en Go = 10
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


# --- 2. Contexto y Ciclo de Vida del Servidor con PostgreSQL ---
# Esto gestiona el "pool" de conexiones a la base de datos.
@dataclass
class AppContext:
    db_pool: asyncpg.Pool

@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[AppContext]:
    print("Conectando a la base de datos 'users_service_db'...")
    try:
        pool = await asyncpg.create_pool(
            user="postgres",
            password="Db/26021986",
            database="users_service_db",
            host="localhost",
        )
        print("Pool de conexiones a PostgreSQL creado.")
        yield AppContext(db_pool=pool)
    finally:
        if 'pool' in locals() and pool:
            await pool.close()
            print("🔌 Pool de conexiones a PostgreSQL cerrado.")

# --- 3. Creación del Servidor MCP ---
mcp = FastMCP("TechnicianAgentServer", lifespan=app_lifespan)

# --- 4. Definición de Herramientas para Transacciones Bancarias ---
# Cada herramienta usa el pool de conexiones para interactuar con la DB.
@mcp.tool()
async def get_all_technicians(ctx: Context) -> List[Technician]:
    """
    Devuelve todos los técnicos registrados en la vista user_data_view.
    """
    pool: asyncpg.Pool = ctx.request_context.lifespan_context.db_pool
    async with pool.acquire() as conn:
        query = """
            SELECT id, name, surname, email, phone_number, address, role, isactive
            FROM user_data_view
            WHERE LOWER(role) = 'technician';
        """
        rows = await conn.fetch(query)
        print(f"🔎 get_all_technicians → {len(rows)} técnicos encontrados")

        # Convierte los UUIDs en cadenas antes de pasarlos al modelo
        technicians = []
        for row in rows:
            data = dict(row)
            data["id"] = str(data["id"])
            technicians.append(Technician(**data))

        return technicians

@mcp.tool()
async def suggest_technician(ctx: Context) -> Technician | None:
    """
    Sugiere un técnico activo al azar desde la vista user_data_view.
    """
    pool: asyncpg.Pool = ctx.request_context.lifespan_context.db_pool
    async with pool.acquire() as conn:
        query = """
            SELECT id, name, surname, email, phone_number, address, role, isactive
            FROM user_data_view
            WHERE LOWER(role) = 'technician' AND isactive = TRUE
            ORDER BY RANDOM()
            LIMIT 1;
        """
        row = await conn.fetchrow(query)
        if not row:
            print("⚠️ No se encontró ningún técnico activo.")
            return None

        data = dict(row)
        data["id"] = str(data["id"])  # convertir UUID → str
        print(f"🎯 Técnico sugerido: {data['name']} {data['surname']}")
        return Technician(**data)


@mcp.tool()
async def add_technician(
    ctx: Context,
    document_type_name: str,
    document: str,
    name: str,
    surname: str,
    email: str,
    phone_number: str,
    address: str,
    username: str,
    password: str,
    permissions: str = "{}",
) -> Dict[str, Any]:
    """
    Inserta un nuevo técnico en la base de datos.
    Crea registros en person_profile y user_profile enlazados.
    Todos los campos son obligatorios.
    Valida duplicados por documento y nombre de usuario.
    """

    pool: asyncpg.Pool = ctx.request_context.lifespan_context.db_pool
    async with pool.acquire() as conn:
        try:

            # Validar duplicados por documento
            existing_doc = await conn.fetchrow(
                "SELECT id FROM person_profile WHERE document = $1",
                document
            )
            if existing_doc:
                return {
                    "success": False,
                    "message": f"⚠️ Ya existe un registro con el documento '{document}'."
                }
        
            # Validar duplicados por username
            existing_user = await conn.fetchrow(
                "SELECT id FROM user_profile WHERE username = $1",
                username
            )
            if existing_user:
                return {
                    "success": False,
                    "message": f"⚠️ El nombre de usuario '{username}' ya está en uso."
                }
            
            #  Obtener document_type_id
            doc_type = await conn.fetchrow(
                "SELECT id FROM document_type WHERE name = $1",
                document_type_name
            )
            if not doc_type:
                return {
                    "success": False,
                    "message": f"❌ Tipo de documento '{document_type_name}' no encontrado."
                }


            # Obtener role_id para TECHNICIAN
            role = await conn.fetchrow(
                "SELECT id FROM role WHERE description = 'TECHNICIAN'"
            )
            if not role:
                return {
                    "success": False,
                    "message": "❌ Rol 'TECHNICIAN' no encontrado en la base de datos."
                }

            # Insertar en person_profile
            person_id = str(uuid.uuid4())

            await conn.execute("""
                INSERT INTO person_profile (
                    id, document_type_id, role_id, document, name, surname, email, phone_number, address
                ) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9)
            """, person_id, doc_type["id"], role["id"], document, name, surname, email, phone_number, address)


            # Insertar en user_profile
            user_id = str(uuid.uuid4())
            default_permissions = {"PERMISSIONS": permissions.upper()} if permissions.upper() in ["EDIT", "READ", "ALL", ""] else {"PERMISSIONS": ""}

            await conn.execute("""
                INSERT INTO user_profile (
                    id, username, password, isactive, permissions, person_profile_id
                ) VALUES ($1,$2,$3,TRUE,$4::jsonb,$5)
            """, user_id, username, hashed_password, json.dumps(default_permissions), person_id)


            # Consultar el técnico creado

            new_tech = await conn.fetchrow(
                """
                SELECT 
                    up.id AS user_id,
                    pp.name,
                    pp.surname,
                    pp.email,
                    pp.phone_number,
                    up.username,
                    up.isActive AS is_active,
                    up.permissions,
                    r.description AS role,
                    dt.name AS document_type
                FROM user_profile up
                JOIN person_profile pp ON pp.id = up.person_profile_id
                JOIN role r ON pp.role_id = r.id
                JOIN document_type dt ON pp.document_type_id = dt.id
                WHERE up.id = $1
                """,
                user_id,
            )

            print(f"✅ Técnico agregado: {name} {surname}")
            return {"success": True, "message": f"Técnico '{name} {surname}' agregado correctamente.", "technician": dict(new_tech)}

        except Exception as e:
            print("❌ Error al agregar técnico:", e)
            return {"success": False, "message": f"Error: {str(e)}"}

# --- 5. Ejecución del Servidor ---
if __name__ == "__main__":
    print("🚀 Iniciando TechnicianAgentServer...")
    print("🟢 Ejecutando el servidor MCP...")
    mcp.run()
