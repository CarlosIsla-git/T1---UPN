"""Interfaz empresarial de SGIOL: seis actividades T1 y control de acceso."""
import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from PIL import Image, ImageTk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datos import database as db
from datos.configuracion import CIUDADES, PRIORIDADES, BILLETES, GRAFO
from servicios.algoritmos import *
from vistas.tablas import EnterpriseTable

BASE = Path(__file__).resolve().parents[1]
YELLOW='#FFB900'; DARK='#171B21'; INK='#20252D'; MUTED='#707988'; BG='#F5F6F8'; WHITE='#FFFFFF'; BORDER='#E4E7EB'

class App:
    def __init__(self, root):
        self.root=root
        self.user=None
        self.images={}
        root.title('Trabajo T1 UPN | UPN Cargo · Smart Logistics')
        root.geometry('1280x700')
        root.state('zoomed')
        root.minsize(1100,640)
        root.configure(bg=BG)
        root.option_add('*Font', ('Segoe UI',10))
        style=ttk.Style(root); style.theme_use('clam')
        style.configure('Treeview',rowheight=34,background=WHITE,fieldbackground=WHITE,foreground=INK,borderwidth=0,font=('Segoe UI',10))
        style.configure('Treeview.Heading',background='#F0F2F5',foreground=MUTED,font=('Segoe UI',9,'bold'),padding=10,relief='flat')
        style.map('Treeview',background=[('selected','#FFF0BE')],foreground=[('selected',INK)])
        style.configure('TCombobox',padding=7)
        style.configure('TEntry',padding=7)
        db.init_db()
        self.show_login()

    def label(self,parent,text,size=10,color=INK,bold=False,bg=None,**kw):
        return tk.Label(parent,text=text,font=('Segoe UI',size,'bold' if bold else 'normal'),bg=bg or parent.cget('bg'),fg=color,**kw)

    def button(self,parent,text,command,kind='primary',**kw):
        bg,fg={'primary':(YELLOW,INK),'secondary':('#EBEEF2',INK),'dark':(DARK,WHITE),'danger':('#FCE8EB','#AF2840')}.get(kind,(YELLOW,INK))
        b=tk.Button(parent,text=text,command=command,bg=bg,fg=fg,activebackground='#FFE29A',activeforeground=INK,bd=0,padx=15,pady=9,cursor='hand2',font=('Segoe UI',10,'bold'),**kw)
        b.bind('<Enter>',lambda e:b.config(bg='#FFE29A',fg=INK))
        b.bind('<Leave>',lambda e:b.config(bg=bg,fg=fg))
        return b

    def card(self,parent,**kw):
        return tk.Frame(parent,bg=WHITE,highlightbackground=BORDER,highlightthickness=1,**kw)

    def field(self,parent,label,value='',values=None,secret=False):
        f=tk.Frame(parent,bg=parent.cget('bg'))
        self.label(f,label,9,MUTED,True).pack(anchor='w',pady=(0,5))
        var=tk.StringVar(value=value)
        widget=ttk.Combobox(f,textvariable=var,values=values,state='readonly') if values else ttk.Entry(f,textvariable=var,show='●' if secret else '')
        widget.pack(fill='x')
        return f,var,widget

    def image(self,parent,name,size):
        path=BASE/'assets'/name
        if not path.exists(): return
        pic=Image.open(path); pic.thumbnail(size,Image.Resampling.LANCZOS)
        photo=ImageTk.PhotoImage(pic); self.images[(name,size)]=photo
        tk.Label(parent,image=photo,bg=parent.cget('bg')).pack(pady=12)

    def clear_root(self):
        self.cancel_animation()
        self.root.unbind('<Return>')
        for w in self.root.winfo_children(): w.destroy()

    def show_login(self):
        self.user=None; self.clear_root()
        shell=tk.Frame(self.root,bg=BG); shell.pack(fill='both',expand=True)
        hero=tk.Frame(shell,bg=DARK); hero.place(relx=0,rely=0,relwidth=.52,relheight=1)
        self.label(hero,'UPN CARGO',30,WHITE,True).pack(anchor='w',padx=55,pady=(70,0))
        self.label(hero,'SMART LOGISTICS',12,YELLOW,True).pack(anchor='w',padx=58,pady=(8,25))
        art=tk.Canvas(hero,bg=DARK,height=280,highlightthickness=0); art.pack(fill='x',padx=40)
        def truck(e):
            art.delete('all'); w=art.winfo_width(); x=max(35,(w-360)/2)
            for a,b in [(20,65),(80,220),(w-60,90)]:
                art.create_oval(a,b,a+12,b+12,fill=YELLOW,outline='')
            art.create_line(35,230,w-35,230,fill='#444C58',width=2,dash=(5,9))
            art.create_rectangle(x,75,x+240,203,fill=YELLOW,outline='')
            art.create_polygon(x+248,120,x+300,120,x+350,164,x+350,203,x+248,203,fill='#FFD768',outline='')
            art.create_polygon(x+260,130,x+291,130,x+321,161,x+260,161,fill=DARK)
            art.create_text(x+120,138,text='UPN CARGO',font=('Segoe UI',21,'bold'),fill=DARK)
            for cx in [x+65,x+285]:
                art.create_oval(cx-25,180,cx+25,230,fill='#303844',outline=DARK,width=5)
                art.create_oval(cx-9,196,cx+9,214,fill=YELLOW,outline='')
        art.bind('<Configure>',truck)
        self.label(hero,'Cada pedido, una conexión.',24,WHITE,True).pack(anchor='w',padx=55,pady=(25,10))
        self.label(hero,'Gestiona envíos, compara algoritmos y\nconecta los centros de distribución del Perú.',12,'#A0A8B5',justify='left').pack(anchor='w',padx=55)
        self.label(hero,'TRABAJO T1  /  GRUPO 09',9,'#8993A3',True).pack(side='bottom',anchor='w',padx=55,pady=35)
        right=tk.Frame(shell,bg=BG); right.place(relx=.52,rely=0,relwidth=.48,relheight=1)
        box=self.card(right,padx=35,pady=35); box.place(relx=.5,rely=.5,anchor='center',relwidth=.82)
        self.label(box,'Bienvenido al sistema',23,bold=True).pack(anchor='w')
        self.label(box,'Ingresa con tu cuenta de UPN Cargo.',11,MUTED).pack(anchor='w',pady=(8,26))
        f,u,entry=self.field(box,'USUARIO'); f.pack(fill='x',pady=8)
        f,p,_=self.field(box,'CONTRASEÑA',secret=True); f.pack(fill='x',pady=8)
        error=self.label(box,'',10,'#B92C43',wraplength=320); error.pack(fill='x',pady=10)
        def login():
            result=db.autenticar(u.get(),p.get())
            if not result:
                error.config(text='Usuario o contraseña incorrectos, o cuenta inactiva.'); return
            self.user=result; self.build_shell(); self.navigate('pedidos')
        self.button(box,'Iniciar sesión  →',login).pack(fill='x',pady=8)
        self.label(box,'Acceso al sistema de operaciones logísticas',9,MUTED).pack(pady=(16,0))
        self.root.bind('<Return>',lambda e:login()); entry.focus_set()

    def build_shell(self):
        self.clear_root()
        tk.Frame(self.root,bg=YELLOW,height=4).pack(fill='x')
        side=tk.Frame(self.root,bg=DARK,width=250); side.pack(side='left',fill='y'); side.pack_propagate(False)
        self.label(side,'▣  UPN Cargo',23,WHITE,True).pack(anchor='w',padx=22,pady=(18,2))
        self.label(side,'     Smart Logistics',11,YELLOW,True).pack(anchor='w',padx=22)
        tk.Frame(side,bg='#3B3B2B',height=2).pack(fill='x',padx=22,pady=15)
        self.label(side,'Menú SGIOL',13,WHITE,True).pack(anchor='w',padx=22)
        self.label(side,'Pedidos, rutas y optimización',9,'#8E98A6').pack(anchor='w',padx=22,pady=(6,10))
        self.nav={}
        items=[('pedidos','▣','Gestión de pedidos','OPERACIÓN'),('busqueda','⌕','Búsqueda gráfica','ALGORITMOS'),('orden','≡','Ordenamiento visual',None),('billetes','▤','Billetes voraz',None),('mapa','◇','Mapa + MST',None),('reinas','♛','Reinas interactivas',None)]
        if self.user['rol']=='Administrador': items.append(('usuarios','♙','Gestión de usuarios','ADMINISTRACIÓN'))
        for key,icon,title,group in items:
            if group:self.label(side,group,8,'#737F90',True).pack(anchor='w',padx=25,pady=(12,6))
            b=tk.Button(side,text=f'{icon}   {title}',anchor='w',padx=15,pady=8,bd=0,bg=DARK,fg='#BBC2CC',font=('Segoe UI',10),cursor='hand2',command=lambda k=key:self.navigate(k))
            b.pack(fill='x',padx=12,pady=2); self.nav[key]=b
        self.button(side,'↪  Cerrar sesión',self.show_login,'dark').pack(side='bottom',fill='x',padx=18,pady=10)
        self.label(side,'●  UPN Cargo S.A.C.',10,YELLOW,True).pack(side='bottom',anchor='w',padx=24,pady=4)
        main=tk.Frame(self.root,bg=BG);main.pack(side='left',fill='both',expand=True)
        top=tk.Frame(main,bg=WHITE,height=48);top.pack(fill='x');top.pack_propagate(False)
        self.label(top,'OPERACIONES  /  SGIOL',9,MUTED,True).pack(side='left',padx=26)
        self.label(top,f"●  {self.user['nombre']}  ·  {self.user['rol']}",10,INK).pack(side='right',padx=24)
        self.content=tk.Frame(main,bg=BG);self.content.pack(fill='both',expand=True,padx=26,pady=14)

    def navigate(self,key):
        self.cancel_animation()
        self.active=key
        for name,b in self.nav.items(): b.config(bg='#3C3420' if name==key else DARK,fg=YELLOW if name==key else '#BBC2CC')
        for w in self.content.winfo_children():w.destroy()
        getattr(self,'show_'+key)()

    def heading(self,title,subtitle):
        self.label(self.content,title,23,bold=True).pack(anchor='w')
        self.label(self.content,subtitle,10,MUTED,wraplength=930,justify='left').pack(anchor='w',pady=(5,12))

    def table(self,parent,columns,height=8,widths=None,title='Resultados'):
        return EnterpriseTable(parent,columns,height,widths,title)

    def cancel_animation(self):
        job=getattr(self,'animation_job',None)
        if job:
            self.root.after_cancel(job)
            self.animation_job=None

    def show_pedidos(self):
        self.heading('Gestión de pedidos','ACTIVIDAD 01  ·  Registros estructurados y búsqueda por nombre de cliente')
        data=db.get_all()
        metrics=tk.Frame(self.content,bg=BG);metrics.pack(fill='x',pady=(0,16))
        for title,value in [('PEDIDOS',len(data)),('VALOR DE ENVÍOS',f"S/ {sum(p['Costo'] for p in data):,.2f}"),('PESO TOTAL',f"{sum(p['Peso'] for p in data):,.1f} kg"),('PRIORIDAD ALTA',sum(p['Prioridad']=='Alta' for p in data))]:
            c=self.card(metrics,padx=18,pady=8);c.pack(side='left',fill='x',expand=True,padx=(0,10))
            self.label(c,title,8,MUTED,True).pack(anchor='w');self.label(c,str(value),18,bold=True).pack(anchor='w',pady=(5,0))
        c=self.card(self.content,padx=16,pady=12);c.pack(fill='both',expand=True)
        toolbar=tk.Frame(c,bg=WHITE);toolbar.pack(fill='x',pady=(0,15))
        search=tk.StringVar(); e=ttk.Entry(toolbar,textvariable=search,width=24);e.pack(side='left',padx=(0,8))
        tree=self.table(c,['Código','Cliente','Ciudad','Peso (kg)','Prioridad','Costo (S/)'],widths={'Cliente':220},title='Lista de pedidos')
        def fill(*args):
            tree.delete(*tree.get_children())
            # La actividad 1 requiere coincidencias en el nombre del cliente.
            rows=[p for p in data if search.get().strip().casefold() in p['Cliente'].casefold()]
            for i,p in enumerate(rows):tree.insert('', 'end',iid=p['Codigo'],values=(p['Codigo'],p['Cliente'],p['Ciudad'],f"{p['Peso']:.2f}",p['Prioridad'],f"{p['Costo']:.2f}"),tags=('odd',) if i%2 else ())
            all_rows=data
            self.report_state={'pedidos':[p.copy() for p in rows],'todos':[p.copy() for p in data],'filtro':search.get().strip()}
            tree.set_summary(['Total general',f'{len(all_rows)} pedidos','',f"{sum(p['Peso'] for p in all_rows):.1f} kg",f"{sum(p['Prioridad']=='Alta' for p in all_rows)} altas",f"{sum(p['Costo'] for p in all_rows):,.2f}"],total=len(all_rows))
        self.button(toolbar,'⌕ Buscar cliente',fill,'secondary').pack(side='left')
        self.button(toolbar,'↓ Informe',self.generar_informe,'secondary').pack(side='right',padx=6)
        self.button(toolbar,'+ Nuevo pedido',lambda:self.pedido_dialog()).pack(side='right')
        bottom=tk.Frame(c,bg=WHITE);bottom.pack(side='bottom',fill='x',pady=(8,0),before=tree.container)
        self.label(bottom,'Selecciona un pedido para editarlo o eliminarlo.',9,MUTED).pack(side='left')
        def selected():
            sel=tree.selection()
            if not sel:messagebox.showinfo('Pedidos','Seleccione un pedido.');return
            return next(p for p in db.get_all() if p['Codigo']==sel[0])
        def edit():
            p=selected()
            if p:self.pedido_dialog(p)
        def delete():
            p=selected()
            if p and messagebox.askyesno('Eliminar pedido',f"¿Eliminar {p['Codigo']} de {p['Cliente']}?"):
                db.eliminar_en_db(p['Codigo']);self.navigate('pedidos')
        self.button(bottom,'Eliminar',delete,'danger').pack(side='right')
        self.button(bottom,'Editar pedido',edit,'secondary').pack(side='right',padx=8)
        e.bind('<Return>',fill);search.trace_add('write',fill); tree.bind('<Double-1>',lambda e:edit());fill()

    def pedido_dialog(self,pedido=None):
        win=tk.Toplevel(self.root);win.title('Editar pedido' if pedido else 'Nuevo pedido');win.geometry('550x500');win.configure(bg=WHITE);win.transient(self.root);win.grab_set()
        self.label(win,'Editar pedido' if pedido else 'Registrar pedido',21,bold=True).pack(anchor='w',padx=28,pady=22)
        form=tk.Frame(win,bg=WHITE);form.pack(fill='both',expand=True,padx=28)
        fields={}
        existing=db.get_all(); nums=[int(p['Codigo'][3:]) for p in existing if p['Codigo'].startswith('PED') and p['Codigo'][3:].isdigit()]
        for i,(key,title,vals) in enumerate([('Codigo','Código',None),('Cliente','Cliente',None),('Ciudad','Ciudad',CIUDADES[1:]),('Peso','Peso (kg)',None),('Prioridad','Prioridad',PRIORIDADES[1:]),('Costo','Costo (S/)',None)]):
            value=pedido[key] if pedido else (f'PED{max(nums,default=0)+1:03}' if key=='Codigo' else '')
            f,v,w=self.field(form,title,value,vals);f.grid(row=i//2,column=i%2,sticky='ew',padx=6,pady=12);fields[key]=v
            if pedido and key=='Codigo':w.configure(state='disabled')
        form.columnconfigure((0,1),weight=1)
        def save():
            try:db.guardar_en_db(fields['Codigo'].get(),fields['Cliente'].get(),fields['Ciudad'].get(),float(fields['Peso'].get()),fields['Prioridad'].get(),float(fields['Costo'].get()),editar=bool(pedido))
            except Exception as ex:messagebox.showerror('No se pudo guardar',str(ex),parent=win);return
            win.destroy();self.navigate('pedidos')
        self.button(win,'Guardar pedido',save).pack(fill='x',padx=34,pady=25)

    def generar_informe(self):
        path=filedialog.asksaveasfilename(parent=self.root,title='Guardar estado de Gestión de pedidos',initialfile='Estado de pedidos.pdf',defaultextension='.pdf',filetypes=[('Documento PDF','*.pdf'),('Documento Word','*.docx')])
        if not path:return
        try:
            from servicios.informes import generar
            snapshot=getattr(self,'report_state',{'pedidos':db.get_all()})
            generar(path,**snapshot,usuario=self.user['nombre'] if self.user else '')
        except Exception as ex:messagebox.showerror('Informe',f'No se pudo generar el informe:\n{ex}');return
        messagebox.showinfo('Informe guardado',f'Archivo guardado en:\n{path}')

    def show_busqueda(self):
        self.heading('Encuentra. Observa. Compara.','ACTIVIDAD 02  ·  Cuatro estrategias para localizar un pedido por su código')
        c=self.card(self.content,padx=18,pady=15);c.pack(fill='x')
        data=db.get_all()
        params=[]
        for label,val in [('Código de pedido','PED008'),('Desde posición (1)',1),('Hasta posición',len(data))]:
            f,v,_=self.field(c,label,val); f.pack(side='left',fill='x',expand=True,padx=(0,16));params.append(v)
        result=self.label(self.content,'',10,MUTED,wraplength=950,justify='left');result.pack(fill='x',pady=12)
        body=self.card(self.content,padx=16,pady=12);body.pack(fill='both',expand=True,pady=(0,10))
        tabs=ttk.Notebook(body);tabs.pack(fill='both',expand=True)
        results_tab=tk.Frame(tabs,bg=WHITE,padx=10,pady=10)
        chart=tk.Frame(tabs,bg=WHITE,padx=12,pady=12)
        tabs.add(chart,text='  Comparación gráfica  ');tabs.add(results_tab,text='  Resultados por algoritmo  ')
        tree=self.table(results_tab,['Algoritmo','Pedido encontrado','Comparaciones','Complejidad'],height=4,widths={'Algoritmo':180,'Pedido encontrado':290},title='Resultados de búsqueda')
        explanation=self.label(self.content,'La búsqueda binaria requiere ordenar por código. La acotada solo revisa el intervalo indicado (posiciones en la lista ordenada por código).\nEl gráfico mide pedidos examinados; no incluye el costo de ordenar O(n log n). Para 10 000 pedidos, la binaria examina como máximo 14 posiciones.',9,MUTED,wraplength=950,justify='left');explanation.pack(side='bottom',anchor='w',before=body)
        def run():
            code=params[0].get().strip().upper()
            try:
                lo,hi=int(params[1].get())-1,int(params[2].get())-1
                if not code or not 0<=lo<=hi<len(data):raise ValueError()
            except ValueError:messagebox.showwarning('Búsqueda','Ingrese un código y un intervalo válido entre 1 y el total de pedidos.');return
            ordered=sorted(data,key=lambda p:p['Codigo'].upper())
            results=[buscar_lineal(ordered,code),buscar_lineal_acotada(ordered,code,lo,hi),buscar_binaria_iterativa(ordered,code),buscar_binaria_recursiva(ordered,code,0,len(ordered)-1)]
            names=['Lineal','Lineal acotada','Binaria iterativa','Binaria recursiva']; tree.delete(*tree.get_children())
            for name,(p,count),big in zip(names,results,['O(n)','O(k), k = intervalo','O(log n)','O(log n)']):
                tree.insert('','end',values=(name,f"{p['Codigo']} · {p['Cliente']}" if p else 'No encontrado'+(' en intervalo' if name=='Lineal acotada' else ''),count,big))
            tree.set_summary(['4 algoritmos',f'Código: {code}','',''])
            found=results[0][0]
            result.config(text=f"{found['Codigo']} · {found['Cliente']} · {found['Ciudad']} · S/ {found['Costo']:.2f}" if found else f'No existe un pedido con el código {code}.')
            for w in chart.winfo_children():w.destroy()
            fig=Figure(figsize=(8,3.5),dpi=100,layout='constrained');ax=fig.add_subplot()
            counts=[r[1] for r in results];bars=ax.barh(names,counts,height=.55,color=[YELLOW,'#FFD873',DARK,'#7F8C9F']);ax.invert_yaxis();ax.set_title('Comparaciones por algoritmo',loc='left',pad=16,fontsize=12);ax.tick_params(axis='y',labelsize=10);ax.set_xlabel('Pedidos examinados (menos es mejor)');ax.set_xlim(0,max(counts+[1])*1.2)
            for b,n in zip(bars,counts):ax.text(n+.1,b.get_y()+b.get_height()/2,str(n),va='center')
            for spine in ax.spines.values():spine.set_visible(False)
            cv=FigureCanvasTkAgg(fig,chart);cv.draw();cv.get_tk_widget().pack(fill='both',expand=True)
        self.button(c,'Comparar búsquedas →',run).pack(side='right',padx=4)
        if data:run()

    def show_orden(self):
        self.heading('Ordenamiento visual','ACTIVIDAD 03  ·  Observa cada comparación e intercambio en tiempo real')
        c=self.card(self.content,padx=18,pady=15);c.pack(fill='both',expand=True)
        toolbar=tk.Frame(c,bg=WHITE);toolbar.pack(fill='x',pady=(0,8))
        controls=tk.Frame(c,bg=WHITE);controls.pack(fill='x',pady=(0,8))
        stats=self.label(c,'Selecciona un algoritmo para comenzar.',10,INK,justify='left');stats.pack(side='bottom',fill='x',pady=8)
        self.label(c,'Amarillo: pedidos · Coral: posiciones examinadas · Verde: orden final. Peor caso O(n²); inserción mejora a O(n) con datos ordenados.',9,MUTED,wraplength=950,justify='left').pack(side='bottom',anchor='w')
        chart=tk.Frame(c,bg=WHITE);chart.pack(fill='both',expand=True)
        fig=Figure(figsize=(9,3.6),dpi=100,layout='constrained');ax=fig.add_subplot()
        cv=FigureCanvasTkAgg(fig,chart);cv.get_tk_widget().pack(fill='both',expand=True)
        state={'iterator':None,'paused':False,'method':'','rows':db.get_all()}
        self.sort_state=state
        delay=tk.IntVar(value=140)
        self.label(controls,'Velocidad (ms por paso)',9,MUTED).pack(side='left')
        tk.Scale(controls,from_=20,to=600,resolution=20,orient='horizontal',variable=delay,bg=WHITE,highlightthickness=0,length=150).pack(side='left',padx=8)
        def draw(rows,title,active=(),done=False):
            ax.clear();state['rows']=rows
            costs=[p['Costo'] for p in rows]
            bars=ax.bar(range(len(rows)),costs,color=['#23A879' if done else ('#EB795B' if i in active else YELLOW) for i in range(len(rows))],width=.65)
            ax.bar_label(bars,labels=[f'{v:,.2f}' if v%1 else f'{v:,.0f}' for v in costs],padding=5,fontsize=8,fontweight='bold')
            ax.set_xticks(range(len(rows)),[p['Codigo'] for p in rows],rotation=45,ha='right',fontsize=8)
            ax.set_ylim(0,max(costs+[1])*1.22);ax.set_title(title,loc='left',fontsize=12,pad=16);ax.set_ylabel('Costo de envío (S/)')
            ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);cv.draw_idle()
        def tick():
            self.animation_job=None
            if state['paused'] or state['iterator'] is None:return
            try:rows,count,active,message=next(state['iterator'])
            except StopIteration:state['iterator']=None;return
            done=message=='Ordenamiento completado'
            stats.config(text=f"{state['method']} · {count} comparaciones · {message}")
            draw(rows,state['method']+' · '+message,active,done)
            if done:state['iterator']=None
            else:self.animation_job=self.root.after(delay.get(),tick)
        def run(method):
            self.cancel_animation();state.update(iterator=pasos_ordenamiento(db.get_all(),method),paused=False,method=method);pause.config(text='Pausar');tick()
        def toggle():
            if state['iterator'] is None:return
            state['paused']=not state['paused'];pause.config(text='Continuar' if state['paused'] else 'Pausar')
            if state['paused']:self.cancel_animation()
            else:tick()
        def reset():
            self.cancel_animation();state.update(iterator=None,paused=False);pause.config(text='Pausar');stats.config(text='Estado inicial restaurado.');draw(db.get_all(),'Estado inicial de los pedidos')
        def compare():
            self.cancel_animation();state['iterator']=None
            data=db.get_all();results=[f(data) for f in [ordenar_burbuja,ordenar_seleccion,ordenar_insercion]]
            stats.config(text='   |   '.join(f'{name}: {r[1]} comparaciones' for name,r in zip(['Burbuja','Selección','Inserción'],results)))
            draw(results[2][0],'Comparación final · costo de menor a mayor',done=True)
        for name in ['Burbuja','Selección','Inserción']:self.button(toolbar,name,lambda name=name:run(name),'secondary').pack(side='left',padx=(0,8))
        self.button(toolbar,'Comparar los tres',compare).pack(side='left')
        pause=self.button(controls,'Pausar',toggle,'secondary');pause.pack(side='left',padx=8)
        self.button(controls,'Reiniciar',reset,'secondary').pack(side='left')
        draw(db.get_all(),'Estado inicial de los pedidos')

    def show_billetes(self):
        self.heading('Viáticos, en menos billetes','ACTIVIDAD 04  ·  Estrategia voraz con denominaciones S/ 200, 100, 50, 20 y 10')
        top=self.card(self.content,padx=18,pady=8);top.pack(fill='x')
        f,amount,_=self.field(top,'Monto a entregar (S/)','380');f.pack(side='left',padx=(0,18))
        for n in [380,670,920]:self.button(top,f'S/ {n}',lambda n=n:(amount.set(str(n)),run()),'secondary').pack(side='right',padx=5,pady=15)
        note=self.label(self.content,'Se elige el mayor billete que cabe en el saldo, con disponibilidad ilimitada. No siempre es óptimo: con [1, 3, 4] y monto 6, el voraz usa 3 monedas; 3 + 3 usa solo 2.',9,MUTED,wraplength=950,justify='left');note.pack(side='bottom',fill='x',pady=(8,0))
        content=tk.Frame(self.content,bg=BG);content.pack(fill='both',expand=True,pady=(14,0))
        content.columnconfigure(0,weight=1,uniform='billetes');content.columnconfigure(1,weight=1,uniform='billetes');content.rowconfigure(0,weight=1)
        left=self.card(content,padx=16,pady=12);left.grid(row=0,column=0,sticky='nsew',padx=(0,12))
        self.label(left,'Billetes disponibles',16,bold=True).pack(anchor='w')
        self.label(left,'Nueva familia BCRP · Imagen educativa / Infobae',9,MUTED,wraplength=380).pack(side='bottom',fill='x',pady=6)
        picture=tk.Label(left,bg=WHITE);picture.pack(fill='both',expand=True)
        original=Image.open(BASE/'assets/billetes-frente.jpg')
        def resize(e):
            pic=original.copy();pic.thumbnail((max(1,e.width-12),max(1,e.height-12)),Image.Resampling.LANCZOS)
            photo=ImageTk.PhotoImage(pic);picture.config(image=photo);picture.image=photo
        picture.bind('<Configure>',resize)
        right=self.card(content,padx=16,pady=12);right.grid(row=0,column=1,sticky='nsew')
        out=self.table(right,['Billete','Cantidad','Subtotal'],height=5,title='Desglose de entrega')
        out.count.pack_forget()
        def run():
            try:n=int(amount.get());r=calcular_billetes_voraz(n)
            except ValueError:messagebox.showwarning('Monto inválido','Ingrese un entero no negativo y múltiplo de 10.');return
            out.delete(*out.get_children())
            for b in BILLETES:out.insert('','end',values=(f'S/ {b}',r.get(b,0),f'S/ {b*r.get(b,0):,.2f}'))
            out.set_summary(['Total',f'{sum(r.values())} billetes',f'S/ {n:,.2f}'])
        self.button(top,'Calcular →',run).pack(side='left',pady=15);run()

    def show_mapa(self):
        self.heading('La red que conecta al Perú','ACTIVIDAD 05  ·  Una ruta con BFS y una red de costo mínimo con Prim')
        body=tk.Frame(self.content,bg=BG);body.pack(fill='both',expand=True)
        panel=self.card(body,padx=18,pady=18,width=280);panel.pack(side='right',fill='y',padx=(16,0));panel.pack_propagate(False)
        f,origin,_=self.field(panel,'Origen','Lima',list(GRAFO));f.pack(fill='x',pady=8)
        f,dest,_=self.field(panel,'Destino','Cusco',list(GRAFO));f.pack(fill='x',pady=8)
        info=self.label(panel,'',10,INK,wraplength=235,justify='left');info.pack(fill='x',pady=10)
        self.label(panel,'LEYENDA',9,MUTED,True).pack(anchor='w',pady=(12,8))
        for color,text in [(YELLOW,'━  Ruta BFS'),('#219E94','━  Árbol mínimo (Prim)'),('#CED3DA','━  Conexiones disponibles')]:self.label(panel,text,10,color).pack(anchor='w',pady=5)
        self.label(panel,'Distancias del caso académico; no son mediciones de carretera. BFS minimiza saltos, no kilómetros. Prim conecta los seis centros con la menor suma de pesos.',9,MUTED,wraplength=235,justify='left').pack(anchor='w',pady=22)
        c=self.card(body);c.pack(side='left',fill='both',expand=True)
        canvas=tk.Canvas(c,bg='#EBF3F7',highlightthickness=0);canvas.pack(fill='both',expand=True)
        geometry=json.loads((BASE/'assets/peru.json').read_text(encoding='utf-8'))
        polygons=geometry['coordinates'] if geometry['type']=='MultiPolygon' else [geometry['coordinates']]
        geo={'Piura':(-80.63,-5.19),'Chiclayo':(-79.84,-6.77),'Trujillo':(-79.03,-8.11),'Lima':(-77.04,-12.05),'Arequipa':(-71.54,-16.40),'Cusco':(-71.97,-13.53)}
        state={'ruta':None,'mst':[]}
        def draw(e=None):
            canvas.delete('all');w,h=canvas.winfo_width(),canvas.winfo_height();scale=min((w-100)/13.5,(h-65)/19)
            def xy(lon,lat):return (w/2+(lon+75.2)*scale,30+(-lat)*scale)
            for poly in polygons:
                pts=[v for lon,lat,*_ in poly[0] for v in xy(lon,lat)]
                if len(pts)>=6:canvas.create_polygon(pts,fill='#FFFFFF',outline='#B9C8CD',width=1)
            coords={k:xy(*v) for k,v in geo.items()}
            for u in GRAFO:
                for v in GRAFO[u]:
                    if u<v:canvas.create_line(*coords[u],*coords[v],fill='#CED3DA',width=2)
            for u,v,d in state['mst']:canvas.create_line(*coords[u],*coords[v],fill='#219E94',width=3)
            route=state['ruta'] or []
            for u,v in zip(route,route[1:]):canvas.create_line(*coords[u],*coords[v],fill=YELLOW,width=5)
            for name,(x,y) in coords.items():
                canvas.create_oval(x-5,y-5,x+5,y+5,fill=DARK,outline=YELLOW,width=2)
                canvas.create_text(x+10,y-6,text=name,anchor='w',font=('Segoe UI',10,'bold'),fill=INK)
            canvas.create_text(20,h-25,text='OCÉANO PACÍFICO',anchor='w',fill='#819CAB',font=('Segoe UI',9))
        def run():
            route=buscar_ruta_bfs(origin.get(),dest.get());mst,cost=calcular_mst_prim();state.update(ruta=route,mst=mst)
            distance=sum(GRAFO[u][v] for u,v in zip(route,route[1:]))
            info.config(text=f"RUTA\n{' → '.join(route)}\n\nDISTANCIA\n{distance:,} km · {len(route)-1} tramos\n{max(0,len(route)-2)} ciudades intermedias\n\nRED MÍNIMA\n{cost:,} km · {len(mst)} conexiones")
            draw()
        self.button(panel,'Calcular ruta y MST',run).pack(fill='x',before=info,pady=10)
        canvas.bind('<Configure>',draw);run()

    def show_reinas(self):
        self.heading('Ocho reinas, cero conflictos','ACTIVIDAD 06  ·  Explora todas las soluciones con backtracking')
        body=tk.Frame(self.content,bg=BG);body.pack(fill='both',expand=True)
        c=self.card(body);c.pack(side='left',fill='both',expand=True)
        board=tk.Canvas(c,bg=WHITE,highlightthickness=0);board.pack(fill='both',expand=True)
        panel=self.card(body,padx=20,pady=20,width=310);panel.pack(side='right',fill='y',padx=(16,0));panel.pack_propagate(False)
        solutions=resolver_reinas();state={'cells':set(),'index':0}
        self.label(panel,f'{len(solutions)} soluciones válidas',19,bold=True).pack(anchor='w')
        info=self.label(panel,'Haz clic para colocar o retirar reinas.',10,MUTED,wraplength=265,justify='left');info.pack(anchor='w',pady=15)
        def draw(e=None):
            board.delete('all');sz=min(board.winfo_width()-40,board.winfo_height()-40)/8;state['size']=sz
            for r in range(8):
                for col in range(8):
                    x,y=20+col*sz,20+r*sz;here=(r,col) in state['cells'];conflict=here and any((i,j)!=(r,col) and (i==r or j==col or abs(i-r)==abs(j-col)) for i,j in state['cells'])
                    board.create_rectangle(x,y,x+sz,y+sz,fill='#EE7B88' if conflict else ('#FFE8A1' if (r+col)%2==0 else DARK),outline=WHITE)
                    if here:board.create_text(x+sz/2,y+sz/2,text='♛',font=('Segoe UI Symbol',max(12,int(sz*.6))),fill=INK if (r+col)%2==0 else YELLOW)
        def show(delta=0):
            state['index']=(state['index']+delta)%len(solutions);sol=solutions[state['index']];state['cells']={(r,col) for r,col in enumerate(sol)};draw();info.config(text=f"Solución {state['index']+1} de {len(solutions)}\nColumnas por fila: {', '.join(str(c+1) for c in sol)}")
        self.button(panel,'Mostrar solución',show).pack(fill='x',pady=8)
        self.button(panel,'Siguiente solución →',lambda:show(1),'secondary').pack(fill='x',pady=8)
        self.button(panel,'← Solución anterior',lambda:show(-1),'secondary').pack(fill='x',pady=8)
        def clear():state['cells'].clear();draw();info.config(text='Tablero limpio. Coloca ocho reinas sin conflictos.')
        self.button(panel,'Limpiar tablero',clear,'secondary').pack(fill='x',pady=8)
        self.label(panel,'CÓMO FUNCIONA',9,MUTED,True).pack(anchor='w',pady=(20,10))
        self.label(panel,'1. Coloca una reina por fila.\n2. Descarta columnas y diagonales ocupadas.\n3. Retrocede si no hay una posición válida.\n4. Continúa hasta enumerar las soluciones.\n\nLa poda evita explorar estados imposibles. El peor caso sigue siendo factorial; la profundidad de la pila es O(n).\n\nEs una analogía de asignación sin conflictos, no un plan real de rutas u horarios.',10,MUTED,wraplength=265,justify='left').pack(anchor='w')
        def click(e):
            sz=state.get('size',1);col=int((e.x-20)//sz);r=int((e.y-20)//sz)
            if 0<=r<8 and 0<=col<8:
                key=(r,col)
                if key in state['cells']:state['cells'].remove(key)
                else:state['cells'].add(key)
                draw();info.config(text=f"{len(state['cells'])}/8 reinas colocadas.\nLas casillas rojas indican conflictos.")
        board.bind('<Configure>',draw);board.bind('<Button-1>',click)

    def show_usuarios(self):
        db.require_admin(self.user)
        self.heading('Gestión de usuarios','ADMINISTRACIÓN  ·  Cuentas, roles y acceso al sistema')
        c=self.card(self.content,padx=18,pady=18);c.pack(fill='both',expand=True)
        bar=tk.Frame(c,bg=WHITE);bar.pack(fill='x',pady=(0,15))
        tree=self.table(c,['Usuario','Nombre','Rol','Estado'],title='Cuentas del sistema')
        rows=db.get_users(self.user)
        for u,n,r,a in rows:tree.insert('','end',iid=u,values=(u,n,r,'Activo' if a else 'Inactivo'))
        def edit():
            if not tree.selection():messagebox.showinfo('Usuarios','Seleccione un usuario.');return
            self.user_dialog(next(row for row in rows if row[0]==tree.selection()[0]))
        self.button(bar,'+ Nuevo usuario',self.user_dialog).pack(side='left')
        self.button(bar,'Editar / activar / desactivar',edit,'secondary').pack(side='left',padx=10)
        self.label(c,'Administrador: gestiona usuarios y operaciones. Operador: utiliza los seis módulos de logística.',10,MUTED).pack(anchor='w',pady=15)

    def user_dialog(self,row=None):
        win=tk.Toplevel(self.root);win.title('Cuenta de usuario');win.geometry('460x530');win.configure(bg=WHITE);win.transient(self.root);win.grab_set()
        self.label(win,'Editar cuenta' if row else 'Nueva cuenta',22,bold=True).pack(anchor='w',padx=28,pady=20)
        fields=[]
        for label,value,vals,secret in [('Usuario',row[0] if row else '',None,False),('Nombre',row[1] if row else '',None,False),('Contraseña (vacía = conservar)' if row else 'Contraseña','',None,True),('Rol',row[2] if row else 'Operador',['Administrador','Operador'],False)]:
            f,v,w=self.field(win,label,value,vals,secret);f.pack(fill='x',padx=28,pady=8);fields.append(v)
            if row and label=='Usuario':w.configure(state='disabled')
        active=tk.BooleanVar(value=bool(row[3]) if row else True);tk.Checkbutton(win,text='Cuenta activa',variable=active,bg=WHITE).pack(anchor='w',padx=28,pady=10)
        def save():
            try:db.save_user(self.user,*[v.get() for v in fields],active.get(),editar=bool(row))
            except (ValueError,PermissionError) as ex:messagebox.showerror('Usuarios',str(ex),parent=win);return
            win.destroy();self.navigate('usuarios')
        self.button(win,'Guardar cuenta',save).pack(fill='x',padx=28,pady=15)
