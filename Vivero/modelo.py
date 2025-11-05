# modelo.py
# Encapsula el acceso a la base de datos (SQLite) y la lógica de negocio.
import sqlite3
import os
from typing import List, Dict, Any

DB_FOLDER = "data"
DB_PATH = os.path.join(DB_FOLDER, "vivero.db")


class Database:
    def __init__(self, db_path=DB_PATH):
        os.makedirs(DB_FOLDER, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        c = self.conn.cursor()
        # Usuarios
        c.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            nombre TEXT
        )
        """)
        # Invernaderos
        c.execute("""
        CREATE TABLE IF NOT EXISTS invernaderos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            superficie REAL,
            capacidad TEXT,
            sistema_riego TEXT,
            tipo_cultivo TEXT,
            fecha_creacion TEXT,
            responsable TEXT,
            estado TEXT
        )
        """)
        # Enfermedades
        c.execute("""
        CREATE TABLE IF NOT EXISTS enfermedades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            sintomatologia TEXT,
            severidad TEXT
        )
        """)
        self.conn.commit()

    def execute(self, query: str, params: tuple = ()):
        c = self.conn.cursor()
        c.execute(query, params)
        self.conn.commit()
        return c

    def query(self, query: str, params: tuple = ()):
        c = self.conn.cursor()
        c.execute(query, params)
        return c.fetchall()

    def close(self):
        self.conn.close()


class UsuarioModel:
    def __init__(self, db: Database):
        self.db = db
        # Seed some default users if table empty
        rows = self.db.query("SELECT id FROM usuarios LIMIT 1")
        if not rows:
            self.add_user("admin", "admin123", "Administrador")
            self.add_user("tecnico", "tec2025", "Técnico")
    
    def add_user(self, username: str, password: str, nombre: str = ""):
        try:
            self.db.execute(
                "INSERT INTO usuarios (username, password, nombre) VALUES (?, ?, ?)",
                (username, password, nombre)
            )
            return True
        except sqlite3.IntegrityError:
            return False

    def authenticate(self, username: str, password: str) -> bool:
        rows = self.db.query(
            "SELECT * FROM usuarios WHERE username=? AND password=?",
            (username, password)
        )
        return len(rows) == 1

    def list_users(self) -> List[Dict[str, Any]]:
        rows = self.db.query("SELECT id, username, nombre FROM usuarios")
        return [dict(r) for r in rows]

    def delete_user(self, user_id: int):
        self.db.execute("DELETE FROM usuarios WHERE id = ?", (user_id,))
        return True


class InvernaderoModel:
    def __init__(self, db: Database):
        self.db = db

    def add_invernadero(self, data: dict):
        self.db.execute("""
            INSERT INTO invernaderos (nombre, superficie, capacidad, sistema_riego, tipo_cultivo, fecha_creacion, responsable, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("nombre"),
            data.get("superficie"),
            data.get("capacidad"),
            data.get("sistema_riego"),
            data.get("tipo_cultivo"),
            data.get("fecha_creacion"),
            data.get("responsable"),
            data.get("estado", "Operativo")
        ))
        return True

    def list_invernaderos(self) -> List[Dict[str, Any]]:
        rows = self.db.query("SELECT * FROM invernaderos")
        return [dict(r) for r in rows]

    def update_invernadero(self, inv_id: int, data: dict):
        self.db.execute("""
            UPDATE invernaderos
            SET nombre=?, superficie=?, capacidad=?, sistema_riego=?, tipo_cultivo=?, fecha_creacion=?, responsable=?, estado=?
            WHERE id=?
        """, (
            data.get("nombre"),
            data.get("superficie"),
            data.get("capacidad"),
            data.get("sistema_riego"),
            data.get("tipo_cultivo"),
            data.get("fecha_creacion"),
            data.get("responsable"),
            data.get("estado"),
            inv_id
        ))
        return True

    def delete_invernadero(self, inv_id: int):
        self.db.execute("DELETE FROM invernaderos WHERE id=?", (inv_id,))
        return True


class EnfermedadModel:
    def __init__(self, db: Database):
        self.db = db
        # In-memory dict used before saving
        self.temp_enfermedades: Dict[str, dict] = {}

    def add_temp(self, nombre: str, sintomatologia: str, severidad: str):
        # store in memory first keyed by name
        self.temp_enfermedades[nombre] = {
            "nombre": nombre,
            "sintomatologia": sintomatologia,
            "severidad": severidad
        }

    def commit_all_to_db(self):
        for e in self.temp_enfermedades.values():
            self.db.execute("""
                INSERT INTO enfermedades (nombre, sintomatologia, severidad) VALUES (?, ?, ?)
            """, (e['nombre'], e['sintomatologia'], e['severidad']))
        self.temp_enfermedades.clear()
        return True

    def list_enfermedades(self) -> List[Dict[str, Any]]:
        rows = self.db.query("SELECT * FROM enfermedades")
        return [dict(r) for r in rows]
