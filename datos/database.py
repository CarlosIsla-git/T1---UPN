"""Persistencia SQLite, validación y autenticación local."""
from pathlib import Path
import sqlite3
from contextlib import contextmanager
import hashlib
import secrets
import hmac
import math
from datos.iniciales import DATOS_INICIALES
from datos.configuracion import CIUDADES, PRIORIDADES

DB = Path(__file__).resolve().with_name('pedidos.db')
USERS_DB = Path(__file__).resolve().with_name('usuarios.db')

@contextmanager
def connection(path):
    conn = sqlite3.connect(path)
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 260000).hex()
    return salt + ':' + digest

def init_db():
    with connection(USERS_DB) as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS usuarios (usuario TEXT PRIMARY KEY COLLATE NOCASE, nombre TEXT NOT NULL, clave TEXT NOT NULL, rol TEXT NOT NULL, activo INTEGER NOT NULL DEFAULT 1)')
        if conn.execute('SELECT COUNT(*) FROM usuarios').fetchone()[0] == 0:
            conn.execute('INSERT INTO usuarios VALUES (?,?,?,?,?)', ('admin','Administrador',password_hash('admin'),'Administrador',1))
    init_pedidos()

def init_pedidos():
    """Inicializa solo los pedidos; no consulta ni crea cuentas de usuario."""
    with connection(DB) as conn:
        exists = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='pedidos'").fetchone()
        conn.execute('CREATE TABLE IF NOT EXISTS pedidos (Codigo TEXT PRIMARY KEY, Cliente TEXT, Ciudad TEXT, Peso REAL, Prioridad TEXT, Costo REAL)')
        if not exists:
            conn.executemany('INSERT INTO pedidos VALUES (?,?,?,?,?,?)',DATOS_INICIALES)

def autenticar(usuario, clave):
    with connection(USERS_DB) as conn:
        row = conn.execute('SELECT usuario,nombre,clave,rol,activo FROM usuarios WHERE usuario=?',(usuario.strip(),)).fetchone()
    if row and row[4] and hmac.compare_digest(row[2],password_hash(clave,row[2].split(':')[0])):
        return {'usuario':row[0], 'nombre':row[1], 'rol':row[3]}
    return None

def get_users(actor):
    require_admin(actor)
    with connection(USERS_DB) as conn:
        return conn.execute('SELECT usuario,nombre,rol,activo FROM usuarios ORDER BY usuario').fetchall()

def require_admin(actor):
    if not actor:
        raise PermissionError('Acceso exclusivo de administradores.')
    with connection(USERS_DB) as conn:
        row = conn.execute('SELECT rol,activo FROM usuarios WHERE usuario=?',(actor['usuario'],)).fetchone()
    if not row or row != ('Administrador',1):
        raise PermissionError('Acceso exclusivo de administradores.')

def save_user(actor, usuario, nombre, clave, rol, activo=True, editar=False):
    require_admin(actor)
    usuario,nombre=usuario.strip(),nombre.strip()
    if not usuario or not nombre or rol not in ('Administrador','Operador'):
        raise ValueError('Complete usuario, nombre y rol.')
    if not editar and not clave:
        raise ValueError('Ingrese una contraseña.')
    if usuario.lower()==actor['usuario'].lower() and (not activo or rol!='Administrador'):
        raise ValueError('No puede desactivar ni retirar su propio rol administrador.')
    with connection(USERS_DB) as conn:
        if editar:
            conn.execute('UPDATE usuarios SET nombre=?,rol=?,activo=? WHERE usuario=?',(nombre,rol,int(activo),usuario))
            if clave:
                conn.execute('UPDATE usuarios SET clave=? WHERE usuario=?',(password_hash(clave),usuario))
        else:
            try:
                conn.execute('INSERT INTO usuarios VALUES (?,?,?,?,?)',(usuario,nombre,password_hash(clave),rol,int(activo)))
            except sqlite3.IntegrityError:
                raise ValueError('El usuario ya existe.') from None

def get_all():
    with connection(DB) as conn:
        conn.row_factory=sqlite3.Row
        return [dict(row) for row in conn.execute('SELECT * FROM pedidos ORDER BY Codigo COLLATE NOCASE')]

def guardar_en_db(codigo, cliente, ciudad, peso, prioridad, costo, editar=False):
    codigo,cliente=codigo.strip().upper(),cliente.strip()
    if not codigo or not cliente or ciudad not in CIUDADES[1:] or prioridad not in PRIORIDADES[1:]:
        raise ValueError('Complete código, cliente, ciudad y prioridad.')
    if not all(math.isfinite(v) and v>=0 for v in (peso,costo)):
        raise ValueError('Peso y costo deben ser números finitos no negativos.')
    with connection(DB) as conn:
        if editar:
            conn.execute('UPDATE pedidos SET Cliente=?,Ciudad=?,Peso=?,Prioridad=?,Costo=? WHERE upper(Codigo)=?',(cliente,ciudad,peso,prioridad,costo,codigo))
        else:
            if conn.execute('SELECT 1 FROM pedidos WHERE upper(Codigo)=?',(codigo,)).fetchone():
                raise ValueError('El código ya existe. Utilice Editar para modificarlo.')
            conn.execute('INSERT INTO pedidos VALUES (?,?,?,?,?,?)',(codigo,cliente,ciudad,peso,prioridad,costo))

def eliminar_en_db(codigo):
    with connection(DB) as conn:
        conn.execute('DELETE FROM pedidos WHERE Codigo=?',(codigo,))
