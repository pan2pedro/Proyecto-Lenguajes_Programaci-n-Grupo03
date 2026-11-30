import sqlite3
from pathlib import Path
class Inventario:
    def __init__(self,path):
        self.path=str(path); Path(self.path).parent.mkdir(parents=True,exist_ok=True)
        with self.conectar() as con:
            con.execute('''CREATE TABLE IF NOT EXISTS medicamentos(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              nombre TEXT NOT NULL UNIQUE COLLATE NOCASE,
              concentracion INTEGER NOT NULL CHECK(concentracion>0),
              cantidad INTEGER NOT NULL CHECK(cantidad>=0),
              precio REAL NOT NULL CHECK(precio>0),
              vencimiento TEXT NOT NULL)''')
    def conectar(self):
        con=sqlite3.connect(self.path,timeout=10); con.row_factory=sqlite3.Row; con.execute('PRAGMA foreign_keys=ON'); return con
    def listar(self):
        with self.conectar() as con: return [dict(x) for x in con.execute('SELECT * FROM medicamentos ORDER BY nombre').fetchall()]
    def obtener(self,nombre):
        with self.conectar() as con:
            x=con.execute('SELECT * FROM medicamentos WHERE nombre=?',(nombre,)).fetchone(); return dict(x) if x else None
    def ejecutar(self,d):
        op,n=d['operacion'],d['nombre']
        with self.conectar() as con:
            if op=='REGISTRAR':
                con.execute('INSERT INTO medicamentos(nombre,concentracion,cantidad,precio,vencimiento) VALUES(?,?,?,?,?)',(n,d['concentracion'],d['cantidad'],d['precio'],d['vencimiento'])); return f'{n} se registró correctamente.'
            if op=='ACTUALIZAR': con.execute('UPDATE medicamentos SET cantidad=? WHERE nombre=?',(d['cantidad'],n)); return f'Stock de {n} actualizado.'
            if op=='SALIDA': con.execute('UPDATE medicamentos SET cantidad=cantidad-? WHERE nombre=?',(d['cantidad'],n)); return f'Salida registrada: {d["cantidad"]} unidades.'
            if op=='CONSULTAR':
                x=con.execute('SELECT * FROM medicamentos WHERE nombre=?',(n,)).fetchone(); return dict(x) if x else None
            if op=='ELIMINAR': con.execute('DELETE FROM medicamentos WHERE nombre=?',(n,)); return f'Registro de {n} eliminado.'
        raise ValueError('Operación no reconocida.')
