import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import tkinter as tk
from unittest.mock import patch
from datos import database as db
from vistas import App

def walk(w):
 for child in w.winfo_children():
  yield child
  yield from walk(child)

with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
 with patch.multiple(db,DB=Path(d)/'pedidos.db',USERS_DB=Path(d)/'usuarios.db'):
  root=tk.Tk();app=App(root);root.state('normal');root.geometry('1280x680+0+0');root.update()
  errors=[];root.report_callback_exception=lambda *args:errors.append(str(args[1]))
  app.user=db.autenticar('admin','admin');app.build_shell()
  for key in ['pedidos','busqueda','orden','billetes','mapa','reinas','usuarios']:
   app.navigate(key);root.update()
   clipped=[]
   for w in walk(root):
    if isinstance(w,(tk.Button,tk.Label,tk.Canvas)) and w.winfo_ismapped():
     if w.winfo_rooty()+w.winfo_height()>root.winfo_rooty()+root.winfo_height()+2:
      clipped.append((w.winfo_class(),w.cget('text') if isinstance(w,(tk.Button,tk.Label)) else 'canvas'))
   print(key,'CLIPPED',clipped);assert not clipped
   if key=='billetes':
    from vistas.tablas import EnterpriseTable
    t=next(w for w in walk(root) if isinstance(w,EnterpriseTable))
    assert t.winfo_height()>=5*t.rowheight, 'Las cinco denominaciones deben verse completas'
    assert app.animation_job is None
   for w in list(walk(app.content)):
    if isinstance(w,tk.Button) and any(t in w.cget('text') for t in ['Comparar','Calcular','Mostrar solución','Siguiente','anterior','Burbuja','Selección','Inserción']):
     w.invoke();root.update()
   if key=='orden':
    next(w for w in walk(app.content) if isinstance(w,tk.Button) and w.cget('text')=='Burbuja').invoke()
    assert app.animation_job is not None
   if key=='pedidos':
    app.pedido_dialog();root.update()
    for w in root.winfo_children():
     if isinstance(w,tk.Toplevel):w.destroy()
   if key=='usuarios':
    app.user_dialog();root.update()
    for w in root.winfo_children():
     if isinstance(w,tk.Toplevel):w.destroy()
  for ext in ['pdf','docx']:
   path=str(Path(d)/('informe.'+ext))
   with patch('vistas.app.filedialog.asksaveasfilename',return_value=path),patch('vistas.app.messagebox.showinfo'),patch('vistas.app.messagebox.showerror') as err:
    app.generar_informe();assert not err.called,err.call_args;assert Path(path).exists()
  print('CALLBACK ERRORS',errors);assert not errors
  root.destroy()
