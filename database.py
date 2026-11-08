# TODO DE LA BASE DE DATOS
# Aqui solo hay SQLite: crear tabla, guardar, leer, eliminar, buscar
# Solo crear tabla, leer, guardar, eliminar. Nada de ventana.

import sqlite3
from modelos import DATOS_INICIALES

DB = "pedidos.db"  # nombre de la base de datos SQLite

def init_db():
    """Crea tabla pedidos y mete los 15 pedidos si esta vacia."""
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            Codigo TEXT PRIMARY KEY, Cliente TEXT, Ciudad TEXT,
            Peso REAL, Prioridad TEXT, Costo REAL
        )
    """)
    c.execute("SELECT COUNT(*) FROM pedidos")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT INTO pedidos VALUES (?,?,?,?,?,?)", DATOS_INICIALES)
    conn.commit()
    conn.close()

def get_all():
    """Devuelve todos los pedidos como lista de dicts."""
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT * FROM pedidos")
    datos = [{"Codigo": r[0], "Cliente": r[1], "Ciudad": r[2], "Peso": r[3], "Prioridad": r[4], "Costo": r[5]} for r in cur.fetchall()]
    conn.close()
    return datos

def guardar_en_db(codigo, cliente, ciudad, peso, prioridad, costo):
    """Guarda o actualiza. Si el Codigo ya existe, lo reemplaza."""
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO pedidos VALUES (?,?,?,?,?,?)", (codigo, cliente, ciudad, peso, prioridad, costo))
    conn.commit()
    conn.close()

def eliminar_en_db(codigo):
    """Elimina un pedido por su Codigo."""
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("DELETE FROM pedidos WHERE Codigo=?", (codigo,))
    conn.commit()
    conn.close()
