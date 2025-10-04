# -*- coding: utf-8 -*-

from flask import Flask, request
from flask_cors import CORS
from client_mcp import main

app = Flask(__name__)
CORS(app)

@app.route("/query", methods=["POST"])
async def leer_consulta():
    datos = request.get_json()
    print("#####", datos)
    if not datos or "consulta" not in datos:
        return {"error": "El cuerpo de la solicitud debe ser un JSON con la clave 'consulta'"}, 400
    
    resultado = await main(datos.get("consulta"))
    
    return {"data": resultado}

# # --- NUEVO: sugerencia de técnico sin maintenance_id ---
# @app.route("/suggest", methods=["POST"])
# async def sugerir_tecnico():
#     resultado = await main("Sugerir un técnico activo para este mantenimiento")
#     return {"data": resultado}

# @app.route("/technicians", methods=["POST"])
# async def listar_tecnicos():
#     resultado = await main("Traer todos los técnicos activos")
#     return {"data": resultado}


if __name__ == "__main__":
    app.run(debug=True)