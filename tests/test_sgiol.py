import unittest,tempfile,sqlite3
from pathlib import Path
from unittest.mock import patch
from datos import database as db
from servicios import algoritmos as a
from datos.iniciales import DATOS_INICIALES
from datos.configuracion import GRAFO
from modelos import Pedido
from servicios.informes import generar

class Algorithms(unittest.TestCase):
 def setUp(self):self.data=[Pedido(*p).a_dict() for p in DATOS_INICIALES]
 def test_searches(self):
  for code in ['ped001','PED015','NONE']:
   for f,args in [(a.buscar_lineal,()),(a.buscar_lineal_acotada,(0,14)),(a.buscar_binaria_iterativa,()),(a.buscar_binaria_recursiva,(0,14))]:
    p,_=f(self.data,code,*args);self.assertEqual(p['Codigo'] if p else None,code.upper() if code!='NONE' else None)
 def test_bounds(self):self.assertEqual(a.buscar_lineal_acotada(self.data,'PED015',0,4),(None,5))
 def test_sorts(self):
  for rows in [[],self.data,[{'Codigo':str(i),'Costo':v} for i,v in enumerate([3,2,3,0,2])]]:
   for f in [a.ordenar_burbuja,a.ordenar_seleccion,a.ordenar_insercion]:self.assertEqual([x['Costo'] for x in f(rows)[0]],sorted(x['Costo'] for x in rows))
 def test_greedy_optimal(self):
  best=[0]+[10000]*100
  for n in range(1,101):best[n]=min(best[n-b//10]+1 for b in a.BILLETES if b//10<=n)
  for n in range(101):self.assertEqual(sum(a.calcular_billetes_voraz(n*10).values()),best[n])
  for n in [-10,385,3.2]:
   with self.assertRaises(ValueError):a.calcular_billetes_voraz(n)
 def test_graph(self):
  edges,total=a.calcular_mst_prim();self.assertEqual((len(edges),total),(5,2300))
  for u in GRAFO:
   for v in GRAFO:
    route=a.buscar_ruta_bfs(u,v);self.assertEqual((route[0],route[-1]),(u,v))
    for x,y in zip(route,route[1:]):self.assertIn(y,GRAFO[x])
 def test_queens(self):
  sols=a.resolver_reinas();self.assertEqual(len(set(sols)),92)
  for sol in sols:
   self.assertEqual(len(set(sol)),8)
   for i,c in enumerate(sol):self.assertTrue(all(abs(c-d)!=i-j for j,d in enumerate(sol[:i])))
 def test_exports(self):
  with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as d:
   for ext in ['pdf','docx']:
    p=Path(d)/('informe.'+ext);generar(p,self.data);self.assertGreater(p.stat().st_size,1000)
   self.assertTrue((Path(d)/'informe.pdf').read_bytes().startswith(b'%PDF'))

class Database(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent);p=Path(self.tmp.name);self.patch=patch.multiple(db,DB=p/'pedidos.db',USERS_DB=p/'usuarios.db');self.patch.start();db.init_db();self.admin=db.autenticar('admin','admin')
 def tearDown(self):self.patch.stop();self.tmp.cleanup()
 def test_seed_auth(self):
  self.assertEqual(len(db.get_all()),15);self.assertIsNotNone(self.admin);self.assertIsNone(db.autenticar('admin','wrong'))
  with db.connection(db.USERS_DB) as c:self.assertNotEqual(c.execute('SELECT clave FROM usuarios').fetchone()[0],'admin')
  db.init_db();self.assertEqual(len(db.get_users(self.admin)),1)
 def test_roles(self):
  db.save_user(self.admin,'operador','Operador','clave','Operador');op=db.autenticar('operador','clave')
  with self.assertRaises(PermissionError):db.get_users(op)
  db.save_user(self.admin,'operador','Operador','','Operador',False,True);self.assertIsNone(db.autenticar('operador','clave'))
  with self.assertRaises(ValueError):db.save_user(self.admin,'admin','Admin','','Operador',False,True)
 def test_crud(self):
  with self.assertRaises(ValueError):db.guardar_en_db('ped001','Otro','Lima',1,'Alta',10)
  db.guardar_en_db('ped099','Cliente','Lima',1,'Alta',20);db.guardar_en_db('PED099','Editado','Cusco',2,'Media',30,True)
  self.assertEqual(next(p for p in db.get_all() if p['Codigo']=='PED099')['Cliente'],'Editado');db.eliminar_en_db('PED099');self.assertEqual(len(db.get_all()),15)
 def test_validation_empty(self):
  with self.assertRaises(ValueError):db.guardar_en_db('PED099','Cliente','Lima',float('nan'),'Alta',1)
  for p in db.get_all():db.eliminar_en_db(p['Codigo'])
  db.init_db();self.assertEqual(db.get_all(),[])


class Animation(unittest.TestCase):
 def test_steps_preserve_records_and_match_algorithms(self):
  data=[Pedido(*p).a_dict() for p in DATOS_INICIALES]
  for name,fn in [('Burbuja',a.ordenar_burbuja),('Selección',a.ordenar_seleccion),('Inserción',a.ordenar_insercion)]:
   for rows in [[],data,[{'Codigo':str(i),'Costo':x} for i,x in enumerate([2,1,2,0])]]:
    steps=list(a.pasos_ordenamiento(rows,name));expected=fn(rows)
    self.assertEqual(steps[-1][0],expected[0]);self.assertEqual(steps[-1][1],expected[1])
    for state,count,active,message in steps:
     self.assertEqual(sorted(p['Codigo'] for p in state),sorted(p['Codigo'] for p in rows))
    self.assertEqual(steps[-1][3],'Ordenamiento completado')

class ReportePedidos(unittest.TestCase):
 def test_reporte_filtrado_y_vacio(self):
  from docx import Document
  data=[Pedido(*p).a_dict() for p in DATOS_INICIALES]
  with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as d:
   for subset in [data[:2],[]]:
    path=Path(d)/'estado.docx'
    generar(path,subset,todos=data,filtro='Cliente',usuario='Administrador',fecha='08/11/2026 19:00')
    doc=Document(path)
    text=' '.join(p.text for p in doc.paragraphs)
    self.assertIn('Gestión de pedidos',text);self.assertIn('Filtro de cliente: Cliente',text)
    table=' '.join(c.text for r in doc.tables[1].rows for c in r.cells)
    self.assertIn('Total listado',table);self.assertIn('Total general',table)
    self.assertNotIn('PED003',table)
    if subset:self.assertIn('PED001',table);self.assertIn('PED002',table)
    else:self.assertIn('Sin resultados',table)
