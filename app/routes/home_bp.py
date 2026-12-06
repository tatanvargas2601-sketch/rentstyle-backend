from flask import Blueprint, jsonify
from sqlalchemy import text

from app.database.database import db

home_bp = Blueprint("home", __name__, url_prefix="/")


@home_bp.route("", methods=["GET"])
def home():
    """Ruta de bienvenida"""
    return (
        jsonify(
            {
                "status": "success",
                "message": "Bienvenido a RentStyle API",
                "version": "1.0.0",
                "endpoints": {
                    "health": "/health",
                    "usuarios": "/api/usuarios",
                    "prendas": "/api/prendas",
                    "reservas": "/api/reservas",
                    "categorias": "/api/categorias",
                    "inventario": "/api/inventario",
                },
            }
        ),
        200,
    )


@home_bp.route("health", methods=["GET"])
def health():
    """Verifica el estado de la API y la conexión a la base de datos"""
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as exc:
        return (
            jsonify({"status": "error", "database": "unreachable", "detail": str(exc)}),
            500,
        )
