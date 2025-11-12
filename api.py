# -*- coding: utf-8 -*-

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, verify_jwt_in_request
from functools import wraps
from client_mcp import main
from config import Config
import asyncio


app = Flask(__name__)
CORS(app)

# Configuración de JWT
app.config.from_object(Config)
jwt = JWTManager(app)


# Middleware para proteger todas las rutas
def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
        except Exception as e:
            return jsonify({"error": "Token inválido o ausente", "details": str(e)}), 401
        return fn(*args, **kwargs)
    return wrapper


@app.route("/query", methods=["POST"])
@token_required
def leer_consulta():
    datos = request.get_json()
    print("#####", datos)
    if not datos or "consulta" not in datos:
        return {"error": "El cuerpo de la solicitud debe ser un JSON con la clave 'consulta'"}, 400
    
    # Ejecutar la función async de forma segura
    resultado = asyncio.run(main(datos.get("consulta")))
    
    return {"data": resultado}


if __name__ == "__main__":
    app.run(debug=True)