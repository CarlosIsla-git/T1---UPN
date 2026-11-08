# vistas.py - INTERFAZ + ALGORITMOS
# DISENO TAL CUAL EL ORIGINAL: mismo header, sidebar, formulario, pill, tabla, ventana Editar 720x470
# Solo se cambiaron nombres de variables y se ordeno el codigo

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from collections import deque
from PIL import Image, ImageTk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from modelos import *
from database import init_db, get_all, guardar_en_db, eliminar_en_db

try:
    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    DOCX_OK = True
except Exception:
    DOCX_OK = False

# ---------- ALGORITMOS PUROS ----------

def buscar_pedidos_por_texto(lista_pedidos, texto_busqueda):
    """P2 REQUISITO: busca pedidos cuyo Codigo o Cliente CONTENGA el texto.
    Ej: 'torres' -> Carlos, Maria, Jorge... / 'PED005' -> solo ese. Usa lower() para no distinguir mayusculas."""
    texto = texto_busqueda.lower().strip()
    if not texto or texto == "búsqueda":
        return lista_pedidos
    return [p for p in lista_pedidos if texto in p["Codigo"].lower() or texto in p["Cliente"].lower() or texto in p["Ciudad"].lower()]

def buscar_lineal(lista_pedidos, codigo_buscado):
    """P2 Lineal O(n). Recorre uno por uno."""
    comparaciones = 0
    for pedido in lista_pedidos:
        comparaciones += 1
        if pedido["Codigo"] == codigo_buscado:
            return pedido, comparaciones
    return None, comparaciones
# (SE AÑADIO)
def buscar_lineal_acotada(lista_pedidos, codigo_buscado, inicio, fin):
    """P2: Búsqueda lineal acotada entre dos posiciones."""
    comparaciones = 0

    inicio = max(0, inicio)
    fin = min(fin, len(lista_pedidos) - 1)

    for i in range(inicio, fin + 1):
        comparaciones += 1

        if lista_pedidos[i]["Codigo"] == codigo_buscado:
            return lista_pedidos[i], comparaciones

    return None, comparaciones

def buscar_binaria_iterativa(lista_ordenada, codigo_buscado):
    """P2 Binaria O(log n). Requiere lista ordenada por Codigo."""
    izq, der, comparaciones = 0, len(lista_ordenada) - 1, 0
    while izq <= der:
        comparaciones += 1
        medio = (izq + der) // 2
        if lista_ordenada[medio]["Codigo"] == codigo_buscado:
            return lista_ordenada[medio], comparaciones
        elif lista_ordenada[medio]["Codigo"] < codigo_buscado:
            izq = medio + 1
        else:
            der = medio - 1
    return None, comparaciones

def buscar_binaria_recursiva(lista_ordenada, codigo_buscado, izq, der, comparaciones=0):
    """P2 Binaria recursiva O(log n)."""
    if izq > der:
        return None, comparaciones
    comparaciones += 1
    medio = (izq + der) // 2
    if lista_ordenada[medio]["Codigo"] == codigo_buscado:
        return lista_ordenada[medio], comparaciones
    elif lista_ordenada[medio]["Codigo"] < codigo_buscado:
        return buscar_binaria_recursiva(lista_ordenada, codigo_buscado, medio + 1, der, comparaciones)
    else:
        return buscar_binaria_recursiva(lista_ordenada, codigo_buscado, izq, medio - 1, comparaciones)

def ordenar_burbuja(lista_pedidos):
    """P3 Burbuja O(n²). Compara parejas y las intercambia."""
    lista = [p.copy() for p in lista_pedidos]
    comparaciones, pasos = 0, []
    for i in range(len(lista)):
        for j in range(len(lista) - i - 1):
            comparaciones += 1
            if lista[j]["Costo"] > lista[j + 1]["Costo"]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                pasos.append([x["Costo"] for x in lista])
    return lista, comparaciones, pasos

def ordenar_seleccion(lista_pedidos):
    """P3 Seleccion O(n²). Busca el menor y lo pone al inicio."""
    lista = [p.copy() for p in lista_pedidos]
    comparaciones = 0
    for i in range(len(lista) - 1):
        indice_menor = i
        for j in range(i + 1, len(lista)):
            comparaciones += 1
            if lista[j]["Costo"] < lista[indice_menor]["Costo"]:
                indice_menor = j
        if indice_menor != i:
            lista[i], lista[indice_menor] = lista[indice_menor], lista[i]
    return lista, comparaciones

def ordenar_insercion(lista_pedidos):
    """P3 Insercion O(n²). Mejor si ya esta casi ordenado."""
    lista = [p.copy() for p in lista_pedidos]
    comparaciones = 0
    for i in range(1, len(lista)):
        clave, j = lista[i], i - 1
        while j >= 0:
            comparaciones += 1
            if lista[j]["Costo"] > clave["Costo"]:
                lista[j + 1] = lista[j]
                j -= 1
            else:
                break
        lista[j + 1] = clave
    return lista, comparaciones

def calcular_billetes_voraz(monto):
    """P4 Voraz: siempre agarra el billete mas grande que cabe. Optimo con billetes peruanos."""
    resultado, restante = {}, monto
    for billete in BILLETES:
        cantidad = restante // billete
        if cantidad:
            resultado[billete] = cantidad
            restante -= cantidad * billete
    return resultado

def buscar_ruta_bfs(origen, destino):
    """P5 BFS: menos ciudades intermedias, usa cola."""
    cola = deque([[origen]])
    visitados = set()
    while cola:
        ruta = cola.popleft()
        nodo = ruta[-1]
        if nodo == destino:
            return ruta
        if nodo not in visitados:
            visitados.add(nodo)
            for vecino in GRAFO.get(nodo, {}):
                cola.append(ruta + [vecino])
    return None

def calcular_mst_prim():
    """P5 Prim: conecta todas las ciudades con menor costo total."""
    visitadas, aristas, total = {"Lima"}, [], 0
    while len(visitadas) < len(GRAFO):
        menor_costo, mejor_arista = float('inf'), None
        for u in visitadas:
            for v, c in GRAFO.get(u, {}).items():
                if v not in visitadas and c < menor_costo:
                    menor_costo, mejor_arista = c, (u, v, c)
        if not mejor_arista:
            break
        aristas.append(mejor_arista)
        total += mejor_arista[2]
        visitadas.add(mejor_arista[1])
    return aristas, total

# ======================================================================
# CLASE PRINCIPAL App - S
# ======================================================================
class App:
    def __init__(self, root):
        self.root = root
        root.title("UPN CARGO S.A.C. - SMART LOGISTICS")
        root.geometry("1290x680")
        root.configure(bg=COLOR_FONDO)
        self.pedido_en_edicion_codigo = None
        init_db()
        self._crear_header()
        self._crear_sidebar()
        self.show_p1()

    # ----- HELPERS -----
    def _limpiar(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _label(self, parent, texto, negrita=True, size=10, bg=COLOR_BLANCO, fg=COLOR_NEGRO):
        return tk.Label(parent, text=texto, font=("Segoe UI", size, "bold" if negrita else "normal"), bg=bg, fg=fg)

    def _boton(self, parent, texto, comando, bg=COLOR_AMARILLO, fg=COLOR_NEGRO):
        b = tk.Button(parent, text=texto, bg=bg, fg=fg, font=("Arial", 9, "bold"),
                      bd=0, padx=12, pady=7, cursor="hand2", command=comando,
                      activebackground=COLOR_NEGRO, activeforeground=COLOR_AMARILLO)
        b.bind("<Enter>", lambda e: b.config(bg=COLOR_NEGRO, fg=COLOR_AMARILLO))
        b.bind("<Leave>", lambda e: b.config(bg=bg, fg=fg))
        return b

    def _titulo_pantalla(self, texto):
        self._label(self.content, texto, size=14, bg=COLOR_FONDO).pack(anchor="w")

    def _crear_tarjeta(self, parent, titulo, valor):
        card = tk.Frame(parent, bg=COLOR_BLANCO, bd=1, relief="solid", highlightbackground="#E5E5E5")
        tk.Label(card, text=titulo, font=("Segoe UI", 8, "bold"), bg=COLOR_BLANCO, fg="#555555").pack(pady=(6, 0))
        lbl_valor = tk.Label(card, text=valor, font=("Segoe UI", 14, "bold"), bg=COLOR_BLANCO, fg=COLOR_NEGRO)
        lbl_valor.pack(pady=(0, 6))
        card.lbl_valor = lbl_valor
        return card

    # ----- HEADER + SIDEBAR - TAL CUAL -----
    def _crear_header(self):
        header = tk.Frame(self.root, bg=COLOR_AMARILLO, height=72)
        header.pack(fill="x"); header.pack_propagate(False)
        try:
            img = Image.open("far.jpeg").resize((230, 62))
            self.logo = ImageTk.PhotoImage(img)
            tk.Label(header, image=self.logo, bg=COLOR_AMARILLO).pack(side=tk.LEFT, padx=12)
        except Exception:
            tk.Label(header, text="🚚 UPN CARGO S.A.C.", font=("Segoe UI", 16, "bold"), bg=COLOR_AMARILLO, fg=COLOR_NEGRO).pack(side=tk.LEFT, padx=20)
        centro = tk.Frame(header, bg=COLOR_AMARILLO); centro.pack(side=tk.LEFT, padx=10)
        tk.Label(centro, text="OPTIMIZACIÓN DE OPERACIONES", font=("Segoe UI", 12, "bold"), bg=COLOR_AMARILLO, fg=COLOR_NEGRO).pack(anchor="w")
        tk.Label(centro, text="Transporte y distribución de productos tecnológicos a nivel nacional", font=("Segoe UI", 9), bg=COLOR_AMARILLO, fg="#1A1A1A").pack(anchor="w")
        tk.Button(header, text="📄 Generar Informe", bg="#e11d48", fg="white", font=("Segoe UI", 10, "bold"), bd=0, padx=15, pady=5, command=self.generar_informe).pack(side=tk.RIGHT, padx=20)
        tk.Frame(self.root, bg=COLOR_NEGRO, height=4).pack(fill="x")
        body = tk.Frame(self.root, bg=COLOR_FONDO); body.pack(fill="both", expand=True)
        self.sidebar = tk.Frame(body, bg=COLOR_NEGRO, width=250); self.sidebar.pack(side=tk.LEFT, fill="y"); self.sidebar.pack_propagate(False)
        self.content = tk.Frame(body, bg=COLOR_FONDO); self.content.pack(side=tk.LEFT, fill="both", expand=True, padx=16, pady=12)

    def _crear_sidebar(self):
        tk.Label(self.sidebar, text="      MENU SGIOL", bg=COLOR_NEGRO, fg=COLOR_AMARILLO, font=("Segoe UI", 11, "bold")).pack(pady=(18, 5), padx=20, anchor="w")
        tk.Frame(self.sidebar, bg=COLOR_AMARILLO, height=3).pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(self.sidebar, text="SISTEMA DE GESTIÓN INTEGRAL DE\n OPERACIONES LOGÍSTICAS - EMPRESA\n UPN CARGO S.A.C. (MÓDULO DE \nPEDIDOS, RUTAS Y OPTIMIZACIÓN)", bg=COLOR_NEGRO, fg=COLOR_BLANCO, font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=(0, 10))
        for txt, cmd in [
            ("📦  Gestiòn de Pedidos", self.show_p1),
            ("🔍  Búsqueda Gráfica", self.show_p2),
            ("📊  Ordenamiento Visual", self.show_p3),
            ("💵  Billetes Voraz", self.show_p4),
            ("🗺  Mapa + MST", self.show_p5),
            ("♛  Reina Interactiva", self.show_p6)]:
            b = tk.Button(self.sidebar, text=txt, bg=COLOR_NEGRO, fg=COLOR_BLANCO, bd=0, anchor="w", padx=22, pady=14,
                          cursor="hand2", font=("Segoe UI", 11, "bold"), command=cmd,
                          activebackground=COLOR_AMARILLO, activeforeground=COLOR_NEGRO)
            b.pack(fill="x", padx=10, pady=3)
            b.bind("<Enter>", lambda e, b=b: b.config(bg=COLOR_AMARILLO, fg=COLOR_NEGRO))
            b.bind("<Leave>", lambda e, b=b: b.config(bg=COLOR_NEGRO, fg=COLOR_BLANCO))
        tk.Frame(self.sidebar, bg="#1A1A1A", height=1).pack(fill="x", padx=20, pady=15)
        tk.Label(self.sidebar, text="UPN CARGO S.A.C.\nSMART LOGISTICS\n2026", bg=COLOR_NEGRO, fg=COLOR_AMARILLO, font=("Segoe UI", 8, "bold"), justify="left").pack(side=tk.BOTTOM, padx=20, pady=15, anchor="w")

    # ----- INFORME WORD -----
    def generar_informe(self):
        """Genera Informe_Tecnico_T1_UPN_CARGO.docx con datos reales de la BD."""
        if not DOCX_OK:
            messagebox.showinfo("Informe", "Instala: pip install python-docx")
            return
        try:
            pedidos = get_all()
            total = len(pedidos)
            costo_total = sum(p["Costo"] for p in pedidos)
            orden = sorted(pedidos, key=lambda x: x["Codigo"])
            _, c_lin = buscar_lineal(pedidos, "PED008")
            _, c_bin = buscar_binaria_iterativa(orden, "PED008")
            _, c_bur, _ = ordenar_burbuja(pedidos)
            _, c_sel = ordenar_seleccion(pedidos)
            _, c_ins = ordenar_insercion(pedidos)
            ruta = buscar_ruta_bfs("Lima", "Cusco")
            costo_ruta = sum(GRAFO[ruta[i]][ruta[i+1]] for i in range(len(ruta)-1)) if ruta else 0
            mst, tot_mst = calcular_mst_prim()
            doc = Document()
            style = doc.styles['Normal']
            style.font.name = 'Calibri'; style.font.size = Pt(11); style.font.color.rgb = RGBColor(0, 0, 0)
            p = doc.add_heading("UPN CARGO S.A.C.", level=0); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs: run.font.color.rgb = RGBColor(0, 0, 0); run.font.size = Pt(28)
            p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p2.add_run("INFORME TÉCNICO T1 - OPTIMIZACIÓN DE OPERACIONES"); r.bold = True; r.font.size = Pt(14)
            doc.add_paragraph(f"Total de pedidos: {total}  |  Costo total: S/. {costo_total:.0f}  |  Fecha: 2026")
            def titulo(num, texto):
                h = doc.add_heading(f"{num} - {texto}", level=1)
                for run in h.runs: run.font.color.rgb = RGBColor(0, 0, 0)
                return h
            titulo("P1", "CRUD y Estructura de Datos")
            doc.add_paragraph(f"Se usó dict y SQLite. Búsqueda de cliente con 'in' + lower es O(n). Se registraron {total} pedidos. El dict permite acceso por Codigo y es legible.")
            titulo("P2", "Búsqueda Lineal vs Binaria")
            doc.add_paragraph(f"Ejemplo PED008: Lineal = {c_lin} comps O(n), Binaria = {c_bin} comps O(log n) pero requiere lista ordenada. Para 10,000: Lineal 10,000 vs Binaria ~14.")
            titulo("P3", "Ordenamiento")
            doc.add_paragraph(f"Burbuja: {c_bur} comps O(n²), Selección: {c_sel} comps O(n²), Inserción: {c_ins} comps O(n²). Inserción es mejor para casi ordenados.")
            titulo("P4", "Algoritmo Voraz - Billetes")
            doc.add_paragraph("380 = 5 billetes (200+100+50+20+10), 670 = 5, 920 = 6. El voraz es óptimo con billetes peruanos, pero falla en otros sistemas. Ej: monedas [1,3,4] monto 6 -> Voraz 4+1+1 = 3, óptimo 3+3 = 2.")
            titulo("P5", "Grafos - BFS y Prim (MST)")
            doc.add_paragraph(f"Ruta BFS Lima -> Cusco: {' -> '.join(ruta)} con {costo_ruta} km. MST Prim: {tot_mst} km, aristas: {mst}. BFS = menos saltos, Prim = menor costo total.")
            titulo("P6", "8 Reinas - Backtracking")
            doc.add_paragraph("Existen 92 soluciones. Prueba fila por fila y retrocede cuando no hay columna segura. Mejor que fuerza bruta porque poda ramas. Desventaja: O(N!) en peor caso.")
            doc.add_heading("Conclusión", level=1)
            doc.add_paragraph("El sistema optimiza búsqueda, ordenamiento, vuelto, rutas y decisiones logísticas usando algoritmos clásicos, con interfaz en colores oficiales UPN.")
            doc.save("Informe_Tecnico_T1_UPN_CARGO.docx")
            messagebox.showinfo("Informe OK", "Informe_Tecnico_T1_UPN_CARGO.docx generado!\nCon datos reales de tu BD.")
        except Exception as e:
            messagebox.showerror("Error informe", str(e))

    # ----- P1 - CRUD + DASHBOARD - TAL CUAL -----
    def show_p1(self):
        self._limpiar()
        self._titulo_pantalla("Gestión & Registro de Información de Clientes")
        frame = tk.LabelFrame(self.content, text=' REGISTRAR NUEVO PEDIDO ', font=('Arial', 10, 'bold'), bg=COLOR_BLANCO, fg=COLOR_NEGRO)
        frame.pack(fill="x", pady=10, padx=5)
        # --- Campos registro: nombres claros ---
        self._label(frame, "Codigo:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.txt_codigo = tk.Entry(frame, width=25, font=('Arial', 10)); self.txt_codigo.grid(row=0, column=1, pady=5)
        self._label(frame, "Cliente:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.txt_cliente = tk.Entry(frame, width=25, font=('Arial', 10)); self.txt_cliente.grid(row=0, column=3, pady=5)
        self._label(frame, "Ciudad:").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        self.cmb_ciudad = ttk.Combobox(frame, values=CIUDADES, width=25); self.cmb_ciudad.grid(row=0, column=5)
        self._label(frame, "Peso:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.txt_peso = tk.Entry(frame, width=25, font=('Arial', 10)); self.txt_peso.grid(row=1, column=1, pady=5)
        self._label(frame, "Prioridad:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.cmb_prioridad = ttk.Combobox(frame, values=PRIORIDADES, width=25); self.cmb_prioridad.grid(row=1, column=3)
        self._label(frame, "Costo:").grid(row=1, column=4, padx=5, pady=5, sticky="w")
        self.txt_costo = tk.Entry(frame, width=25, font=('Arial', 10)); self.txt_costo.grid(row=1, column=5, pady=5)
        # --- BOTONES 1 y 2: Guardar Pedido + Nuevo - MISMO DISENO ---
        self.boton_guardar = tk.Button(frame, text="💾  Guardar Pedido", command=self.guardar_pedido)
        self.boton_guardar.config(width=20, font=('Arial', 9, 'bold'), fg='#DAD5D6', bg='#158645', cursor='hand2', activebackground='#35BD6F')
        self.boton_guardar.grid(row=3, column=0, padx=7, pady=7)
        self.boton_nuevo = tk.Button(frame, text="✨  Nuevo", command=self.limpiar_formulario)
        self.boton_nuevo.config(width=20, font=('Arial', 9, 'bold'), fg='#000000', bg='#FFB900', cursor='hand2', activebackground='#000000', activeforeground='#FFB900')
        self.boton_nuevo.grid(row=3, column=1, padx=7, pady=7)
        self.mensaje = tk.Label(frame, text="👋 Bienvenido a UPN CARGO - Registra un nuevo pedido", bg="white", font=("Segoe UI", 9, "bold"), anchor="w")
        self.mensaje.grid(row=3, column=2, columnspan=4, sticky="we", padx=10, pady=7)

        dash = tk.Frame(self.content, bg=COLOR_FONDO); dash.pack(fill="x", padx=5, pady=(5, 0))
        self.card_total = self._crear_tarjeta(dash, "📦 TOTAL PEDIDOS", "0"); self.card_total.pack(side="left", fill="x", expand=True, padx=5)
        self.card_costo = self._crear_tarjeta(dash, "💰 COSTO TOTAL", "S/. 0"); self.card_costo.pack(side="left", fill="x", expand=True, padx=5)
        self.card_peso = self._crear_tarjeta(dash, "⚖️ PESO TOTAL", "0 kg"); self.card_peso.pack(side="left", fill="x", expand=True, padx=5)
        self.card_alta = self._crear_tarjeta(dash, "🔴 PRIORIDAD ALTA", "0"); self.card_alta.pack(side="left", fill="x", expand=True, padx=5)

        box = tk.LabelFrame(self.content, text=' LISTA DE PEDIDOS ', font=('Arial', 10, 'bold'), bg=COLOR_BLANCO, fg=COLOR_NEGRO)
        box.pack(fill="both", expand=True, padx=5, pady=2)
        top = tk.Frame(box, bg=COLOR_BLANCO)
        top.pack(fill="x", padx=10, pady=8)
        # --- BUSCADOR PILL TAL CUAL TU DISENO ORIGINAL: ovalo gris #D1D5DB ---
        pill = tk.Canvas(top, width=320, height=38, bg=COLOR_BLANCO, highlightthickness=0)
        pill.pack(side="left")
        pill.create_oval(2, 2, 38, 36, fill=COLOR_BLANCO, outline="#D1D5DB", width=1)
        pill.create_oval(284, 2, 318, 36, fill=COLOR_BLANCO, outline="#D1D5DB", width=1)
        pill.create_rectangle(19, 2, 300, 36, fill=COLOR_BLANCO, outline=COLOR_BLANCO)
        pill.create_rectangle(2, 19, 318, 19, fill=COLOR_BLANCO, outline=COLOR_BLANCO)
        pill.create_line(19, 2, 300, 2, fill="#D1D5DB", width=1)
        pill.create_line(19, 36, 300, 36, fill="#D1D5DB", width=1)
        pill.create_text(22, 19, text="🔍", font=("Segoe UI", 11), fill="#6B7280", anchor="w")
        self.txt_buscador = tk.Entry(pill, font=("Segoe UI", 11), bg=COLOR_BLANCO, fg="#6B7280", relief="flat", bd=0, highlightthickness=0, width=22)
        self.e_filtro = self.txt_buscador  # alias, por si otro codigo lo usa
        pill.create_window(48, 19, window=self.txt_buscador, anchor="w")
        def _placeholder(e=None):
            if not self.txt_buscador.get():
                self.txt_buscador.insert(0, "Búsqueda")
                self.txt_buscador.config(fg="#9CA3AF")
        def _quitar_placeholder(e=None):
            if self.txt_buscador.get() == "Búsqueda":
                self.txt_buscador.delete(0, "end")
                self.txt_buscador.config(fg="#111827")
        self.txt_buscador.insert(0, "Búsqueda")
        self.txt_buscador.config(fg="#9CA3AF")
        self.txt_buscador.bind("<FocusIn>", _quitar_placeholder)
        self.txt_buscador.bind("<FocusOut>", _placeholder)
        self.txt_buscador.bind("<KeyRelease>", lambda e: self.buscar_en_tabla())
        # --- BOTONES 3 y 4: Eliminar + Editar - MISMO DISENO ---
        self.boton_eliminar = tk.Button(top, text="🗑️ Eliminar", command=self.eliminar_pedido)
        self.boton_eliminar.config(width=20, font=('Arial', 9, 'bold'), fg='#DAD5D6', bg='#BD152E', cursor='hand2', activebackground='#35BD6F')
        self.boton_eliminar.pack(side="right", padx=8)
        self.boton_edit = tk.Button(top, text="✏️  Editar  ", command=self.abrir_ventana_editar)
        self.boton_edit.config(width=20, font=('Arial', 9, 'bold'), fg='#DAD5D6', bg='#1658A2', cursor='hand2', activebackground='#35BD6F')
        self.boton_edit.pack(side="right", padx=8)
        tf = tk.Frame(box, bg=COLOR_BLANCO)
        tf.pack(fill="both", expand=True, padx=5, pady=3)
        cols = ("Codigo", "Cliente", "Ciudad", "Peso", "Prioridad", "Costo")
        self.tabla_pedidos = ttk.Treeview(tf, columns=cols, show="headings")
        self.tree = self.tabla_pedidos  # alias
        for c in cols:
            self.tabla_pedidos.heading(c, text=c)
            self.tabla_pedidos.column(c, anchor="center", width=120)
        self.tabla_pedidos.pack(side="left", fill="both", expand=True)
        self.tabla_pedidos.bind("<<TreeviewSelect>>", self.mostrar_pedido_seleccionado)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tabla_pedidos.yview)
        sb.pack(side="right", fill="y")
        self.tabla_pedidos.configure(yscrollcommand=sb.set)
        style = ttk.Style()
        style.configure("Treeview.Heading", background=COLOR_AMARILLO, foreground=COLOR_NEGRO, font=('Arial', 10, 'bold'))
        style.configure("Treeview", background=COLOR_BLANCO, foreground=COLOR_NEGRO, rowheight=26)
        style.map("Treeview", background=[('selected', COLOR_AMARILLO)], foreground=[('selected', COLOR_NEGRO)])
        self.cargar_tabla()
        self.actualizar_dashboard()
        self.limpiar_formulario(solo_codigo=True)

    # P1 - Lógica CRUD
    def actualizar_dashboard(self):
        """Actualiza las 4 tarjetas: total, costo, peso, prioridad alta."""
        pedidos = get_all()
        self.card_total.lbl_valor.config(text=str(len(pedidos)))
        self.card_costo.lbl_valor.config(text=f"S/. {sum(p['Costo'] for p in pedidos):.0f}")
        self.card_peso.lbl_valor.config(text=f"{sum(p['Peso'] for p in pedidos):.1f} kg")
        self.card_alta.lbl_valor.config(text=str(sum(1 for p in pedidos if p["Prioridad"] == "Alta")))

    def cargar_tabla(self):
        """Borra la tabla y la vuelve a llenar desde la BD."""
        for i in self.tabla_pedidos.get_children():
            self.tabla_pedidos.delete(i)
        for p in get_all():
            self.tabla_pedidos.insert("", "end", values=(p["Codigo"], p["Cliente"], p["Ciudad"], p["Peso"], p["Prioridad"], p["Costo"]))
        self.actualizar_dashboard()

    def buscar_en_tabla(self):
        """P2: Buscador del pill. Busca por Codigo o Cliente que contenga el texto.
        Ej: 'torres' -> Carlos, Maria, Jorge... / 'PED005' -> solo ese."""
        texto_buscado = self.txt_buscador.get()
        resultados = buscar_pedidos_por_texto(get_all(), texto_buscado)
        for i in self.tabla_pedidos.get_children():
            self.tabla_pedidos.delete(i)
        for p in resultados:
            self.tabla_pedidos.insert('', 'end', values=(p["Codigo"], p["Cliente"], p["Ciudad"], p["Peso"], p["Prioridad"], p["Costo"]))
    def filtrar(self):
        self.buscar_en_tabla()

    def limpiar_formulario(self, solo_codigo=False):
        """BOTON NUEVO: limpia campos, genera Codigo automatico unico y pone focus en Cliente.
        Si solo_codigo=True, pone mensaje de bienvenida en vez de mensaje de Nuevo."""
        self.pedido_en_edicion_codigo = None
        for campo in [self.txt_codigo, self.txt_cliente, self.cmb_ciudad, self.txt_peso, self.cmb_prioridad, self.txt_costo]:
            campo.config(state="normal")
            campo.delete(0, "end")
        # Codigo automatico - Identificador unico, no lo escribe el usuario
        numeros = []
        for p in get_all():
            try:
                numeros.append(int(p["Codigo"].replace("PED", "")))
            except Exception:
                pass
        nuevo_numero = max(numeros) + 1 if numeros else 1
        self.txt_codigo.insert(0, f"PED{nuevo_numero:03d}")
        self.txt_codigo.config(state="readonly")  # Codigo bloqueado, es unico y automatico
        if solo_codigo:
            self.mensaje.config(text="👋 Bienvenido a UPN CARGO - Registra un nuevo pedido", fg="#158645")
        else:
            self.mensaje.config(text="📝 Nuevo pedido - Completa los datos y pulsa Guardar", fg="#1658A2")
            self.txt_cliente.focus_set()
    def nuevo_pedido(self):
        self.limpiar_formulario()

    def limpiar_form(self, solo_codigo=False):
        """Alias de limpiar_formulario, para que el codigo viejo siga funcionando."""
        self.limpiar_formulario(solo_codigo=solo_codigo)

    def mostrar_pedido_seleccionado(self, event=None):
        """Al hacer clic en la tabla: solo avisa cual esta seleccionado, no llena el form. Editar es en Toplevel."""
        try:
            pedido_seleccionado = self.tabla_pedidos.item(self.tabla_pedidos.selection())['values']
        except Exception:
            return
        if not pedido_seleccionado:
            return
        self.mensaje.config(text=f"✏️ Seleccionado {pedido_seleccionado[0]} - {pedido_seleccionado[1]} | Pulsa Editar para modificar", fg="#FFB900")
    def al_seleccionar(self, event=None):
        self.mostrar_pedido_seleccionado(event)

    def guardar_pedido(self):
        """BOTON GUARDAR: Solo CREA nuevos. Editar ya es en Toplevel. Valida y guarda en BD."""
        codigo = self.txt_codigo.get().strip()
        cliente = self.txt_cliente.get().strip(); ciudad = self.cmb_ciudad.get().strip()
        peso_txt = self.txt_peso.get().strip(); prioridad = self.cmb_prioridad.get().strip(); costo_txt = self.txt_costo.get().strip()
        if not codigo or not cliente or not costo_txt:
            messagebox.showwarning("Validacion", "Codigo, Cliente y Costo son obligatorios")
            return
        try:
            peso = float(peso_txt or 0); costo = float(costo_txt)
        except Exception:
            messagebox.showerror("Error", "Peso y Costo deben ser numeros")
            return
        if peso < 0 or costo < 0:
            messagebox.showwarning("Validacion", "Peso y Costo no pueden ser negativos")
            return
        guardar_en_db(codigo, cliente, ciudad, peso, prioridad, costo)
        messagebox.showinfo("Guardado", f"Pedido {codigo} guardado")
        self.mensaje.config(text="👋 Bienvenido a UPN CARGO - Registra un nuevo pedido", fg="#158645")
        self.cargar_tabla()
    def guardar_actualizar(self):
        self.guardar_pedido()

    # ----- EDITAR EN TOPLEVEL - TAL CUAL TU DISENO 720x470 -----
    def abrir_ventana_editar(self):
        """BOTON EDITAR: abre ventana 720x470 con valor viejo gris + valor nuevo editable."""
        self.mensaje.config(text="")
        try:
            pedido_seleccionado = self.tabla_pedidos.item(self.tabla_pedidos.selection())['values']
        except Exception:
            messagebox.showwarning("Seleccione", "Por favor, seleccione una lista")
            return
        if not pedido_seleccionado:
            messagebox.showwarning("Seleccione", "Por favor, seleccione una lista")
            return
        codigo_viejo, cliente_viejo, ciudad_vieja, peso_viejo, prioridad_vieja, costo_viejo = pedido_seleccionado
        self.pedido_en_edicion_codigo = codigo_viejo
        self.valores_viejos_edicion = (cliente_viejo, ciudad_vieja, peso_viejo, prioridad_vieja, costo_viejo)

        self.ventana_editar = tk.Toplevel(self.root)
        self.editar_wind = self.ventana_editar
        self.ventana_editar.title("Editar Pedido")
        self.ventana_editar.geometry("720x470")
        self.ventana_editar.configure(bg="#FFFBEB")
        self.ventana_editar.transient(self.root)
        self.ventana_editar.grab_set()
        self.ventana_editar.resizable(False, False)
        self.ventana_editar.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (720 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (470 // 2)
        self.ventana_editar.geometry(f"720x470+{x}+{y}")

        header = tk.Frame(self.ventana_editar, bg=COLOR_AMARILLO, height=48)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=f"EDITAR PEDIDO  {codigo_viejo}", font=("Segoe UI", 13, "bold"), bg=COLOR_AMARILLO, fg=COLOR_NEGRO).pack(side="left", padx=18, pady=10)
        tk.Label(header, text="Modifica solo lo necesario", font=("Segoe UI", 8), bg=COLOR_AMARILLO, fg="#333333").pack(side="right", padx=18)
        tk.Frame(self.ventana_editar, bg=COLOR_NEGRO, height=3).pack(fill="x")

        card = tk.Frame(self.ventana_editar, bg=COLOR_BLANCO, bd=1, relief="solid", highlightbackground="#E5E5E5")
        card.pack(fill="x", padx=18, pady=12)

        def crear_campo_edicion(parent, fila, col, titulo, valor_viejo, es_combo=False, valores=None, solo_lectura=False):
            f = tk.Frame(parent, bg=COLOR_BLANCO)
            f.grid(row=fila, column=col, padx=16, pady=4, sticky="we")
            tk.Label(f, text=titulo, font=("Segoe UI", 9, "bold"), bg=COLOR_BLANCO, fg="#111827").pack(anchor="w")
            entrada_vieja = tk.Entry(f, width=28, font=("Segoe UI", 10), bg="#F3F4F6", fg="#6B7280", relief="flat", bd=0)
            entrada_vieja.insert(0, str(valor_viejo))
            entrada_vieja.config(state="readonly")
            entrada_vieja.pack(fill="x", pady=(2, 0), ipady=3)
            tk.Frame(f, bg="#E5E7EB", height=1).pack(fill="x")
            if solo_lectura:
                tk.Label(f, text="Codigo no se puede cambiar", font=("Segoe UI", 7), bg=COLOR_BLANCO, fg="#9CA3AF").pack(anchor="w", pady=(4, 0))
                return None
            tk.Label(f, text=f"Nuevo {titulo.lower()}", font=("Segoe UI", 8), bg=COLOR_BLANCO, fg="#1658A2").pack(anchor="w", pady=(5, 0))
            if es_combo:
                entrada_nueva = ttk.Combobox(f, values=valores, width=26, font=("Segoe UI", 10))
                entrada_nueva.set(str(valor_viejo))
            else:
                entrada_nueva = tk.Entry(f, width=28, font=("Segoe UI", 10), fg="#111827", bg="white", relief="solid", bd=1)
                entrada_nueva.insert(0, str(valor_viejo))
            entrada_nueva.pack(fill="x", pady=(2, 0), ipady=2)
            return entrada_nueva

        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)
        crear_campo_edicion(card, 0, 0, "Codigo:", codigo_viejo, solo_lectura=True)
        self.edit_txt_cliente = crear_campo_edicion(card, 1, 0, "Cliente:", cliente_viejo)
        self.edit_cmb_ciudad = crear_campo_edicion(card, 2, 0, "Ciudad:", ciudad_vieja, es_combo=True, valores=["Lima", "Arequipa", "Cusco", "Trujillo", "Piura", "Chiclayo"])
        self.edit_txt_peso = crear_campo_edicion(card, 0, 1, "Peso:", peso_viejo)
        self.edit_cmb_prioridad = crear_campo_edicion(card, 1, 1, "Prioridad:", prioridad_vieja, es_combo=True, valores=["Alta", "Media", "Baja"])
        self.edit_txt_costo = crear_campo_edicion(card, 2, 1, "Costo:", costo_viejo)

        footer = tk.Frame(self.ventana_editar, bg="#FFFBEB")
        footer.pack(fill="x", padx=18, pady=(2, 14))
        tk.Button(footer, text="Cancelar", font=("Segoe UI", 10, "bold"), bg="white", fg="#374151", bd=1, relief="solid", padx=22, pady=6, cursor="hand2", command=self.ventana_editar.destroy).pack(side="right", padx=(8, 0))
        tk.Button(footer, text="Actualizar", font=("Segoe UI", 10, "bold"), bg="#BD152E", fg="white", bd=0, padx=28, pady=6, cursor="hand2", activebackground="#E15370", command=self.guardar_cambios_edicion).pack(side="right")
    def editar_seleccionado(self):
        self.abrir_ventana_editar()

    def guardar_cambios_edicion(self):
        """Boton Actualizar de la ventana Editar: lee los valores AL CLIC, no antes, y guarda."""
        codigo = self.pedido_en_edicion_codigo
        cliente_viejo, ciudad_vieja, peso_viejo, prioridad_vieja, costo_viejo = self.valores_viejos_edicion
        cliente_nuevo = self.edit_txt_cliente.get()
        ciudad_nueva = self.edit_cmb_ciudad.get()
        peso_nuevo = self.edit_txt_peso.get()
        prioridad_nueva = self.edit_cmb_prioridad.get()
        costo_nuevo = self.edit_txt_costo.get()
        cliente = cliente_nuevo.strip() if str(cliente_nuevo).strip() != "" else cliente_viejo
        ciudad = ciudad_nueva.strip() if str(ciudad_nueva).strip() != "" else ciudad_vieja
        prioridad = prioridad_nueva.strip() if str(prioridad_nueva).strip() != "" else prioridad_vieja
        try:
            peso = float(peso_nuevo) if str(peso_nuevo).strip() != "" else float(peso_viejo)
            costo = float(costo_nuevo) if str(costo_nuevo).strip() != "" else float(costo_viejo)
        except Exception:
            messagebox.showerror("Error", "Peso y Costo deben ser numeros")
            return
        if not cliente:
            messagebox.showwarning("Validacion", "Cliente es obligatorio")
            return
        if peso < 0 or costo < 0:
            messagebox.showwarning("Validacion", "Peso y Costo no pueden ser negativos")
            return
        guardar_en_db(codigo, cliente, ciudad, peso, prioridad, costo)
        self.ventana_editar.destroy()
        self.cargar_tabla()
        self.limpiar_form(solo_codigo=True)
        self.mensaje.config(text=f"Registro {codigo} actualizado con éxito", fg="#158645")
        messagebox.showinfo("Actualizado", f"Registro {codigo} actualizado con éxito")
    def actualizar_pedido(self):
        self.guardar_cambios_edicion()

    def eliminar_pedido(self):
        """BOTON ELIMINAR: pide confirmacion y borra el pedido seleccionado."""
        try:
            pedido_seleccionado = self.tabla_pedidos.item(self.tabla_pedidos.selection())['values']; codigo = pedido_seleccionado[0]
        except Exception:
            messagebox.showwarning("Seleccione", "Seleccione un pedido para eliminar")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar pedido {codigo} - {pedido_seleccionado[1]}?"):
            eliminar_en_db(codigo)
            messagebox.showinfo("Eliminado", f"Pedido {codigo} eliminado")
            self.cargar_tabla(); self.limpiar_form()
    def eliminar(self):
        self.eliminar_pedido()

    # ----- P2 - TAL CUAL (SE REEMPLAZO)
     # P2 - BUSQUEDA Y COMPARACION DE 4 ALGORITMOS
    def show_p2(self):
        self._limpiar()
        self._titulo_pantalla("P2: Búsqueda - Comparación de Algoritmos")

        f = tk.Frame(self.content, bg=COLOR_BLANCO)
        f.pack(fill="x", pady=10)

        self._label(f, "Código:").grid(row=0, column=0, padx=8, pady=8)
        self.txt_buscar_codigo = tk.Entry(f, width=15)
        self.txt_buscar_codigo.grid(row=0, column=1, padx=5)

        self._label(f, "Cliente contiene:").grid(row=0, column=2, padx=8)
        self.txt_buscar_cliente = tk.Entry(f, width=20)
        self.txt_buscar_cliente.grid(row=0, column=3, padx=5)

        self._label(f, "Ciudad:").grid(row=0, column=4, padx=8)
        self.cmb_buscar_ciudad = ttk.Combobox(
            f,
            values=CIUDADES,
            width=12,
            state="readonly"
        )
        self.cmb_buscar_ciudad.grid(row=0, column=5, padx=5)

        t = scrolledtext.ScrolledText(
            self.content,
            font=("Consolas", 10),
            height=9,
            bg=COLOR_BLANCO,
            fg=COLOR_NEGRO
        )
        t.pack(fill="x", pady=5)

        chart = tk.Frame(self.content, bg=COLOR_BLANCO)
        chart.pack(fill="both", expand=True, pady=10)

        def buscar():
            codigo = self.txt_buscar_codigo.get().strip().upper()
            cliente = self.txt_buscar_cliente.get().strip().lower()
            ciudad = self.cmb_buscar_ciudad.get().strip()

            pedidos = get_all()

            # Aplicar los filtros seleccionados
            filtrados = [
                p for p in pedidos
                if (not codigo or codigo in p["Codigo"].upper())
                and (not cliente or cliente in p["Cliente"].lower())
                and (not ciudad or ciudad == p["Ciudad"])
            ]

            t.delete("1.0", "end")

            t.insert("end", "RESULTADOS DE LA BUSQUEDA\n")
            t.insert("end", "=" * 55 + "\n")
            t.insert("end", f"Pedidos encontrados: {len(filtrados)}\n\n")

            for p in filtrados:
                t.insert(
                    "end",
                    f'{p["Codigo"]} | {p["Cliente"]} | '
                    f'{p["Ciudad"]} | S/. {p["Costo"]:.2f}\n'
                )

            # Limpiar gráfico anterior
            for w in chart.winfo_children():
                w.destroy()

            # Comparar algoritmos cuando se ingresa un código
            if codigo:
                ordenados = sorted(
                    pedidos,
                    key=lambda p: p["Codigo"].upper()
                )

                resultado_lineal, c_lineal = buscar_lineal(
                    pedidos, codigo
                )

                resultado_acotado, c_acotada = buscar_lineal_acotada(
                    pedidos, codigo, 0, len(pedidos) - 1
                )

                resultado_iterativa, c_iterativa = buscar_binaria_iterativa(
                    ordenados, codigo
                )

                resultado_recursiva, c_recursiva = buscar_binaria_recursiva(
                    ordenados, codigo, 0, len(ordenados) - 1
                )

                t.insert("end", "\nCOMPARACION DE ALGORITMOS\n")
                t.insert("end", "-" * 55 + "\n")

                t.insert(
                    "end",
                    f"Lineal: {c_lineal} comparaciones - O(n)\n"
                )

                t.insert(
                    "end",
                    f"Lineal acotada: {c_acotada} comparaciones - O(k)\n"
                )

                t.insert(
                    "end",
                    f"Binaria iterativa: {c_iterativa} comparaciones - O(log n)\n"
                )

                t.insert(
                    "end",
                    f"Binaria recursiva: {c_recursiva} comparaciones - O(log n)\n"
                )

                t.insert("end", "\n")
               

                # Gráfico comparativo
                nombres = [
                    "Lineal",
                    "Lineal acotada",
                    "Binaria iterativa",
                    "Binaria recursiva"
                ]

                comparaciones = [
                    c_lineal,
                    c_acotada,
                    c_iterativa,
                    c_recursiva
                ]

                fig = Figure(figsize=(7, 3.2), dpi=100)
                fig.patch.set_facecolor(COLOR_BLANCO)

                ax = fig.add_subplot(111)
                ax.set_facecolor(COLOR_CREMA)

                barras = ax.bar(
                    nombres,
                    comparaciones,
                    color=[
                        COLOR_AMARILLO,
                        "#E6A700",
                        COLOR_NEGRO,
                        "#777777"
                    ]
                )

                ax.set_title(
                    f"Comparación de búsquedas: {codigo}",
                    color=COLOR_NEGRO
                )

                ax.set_ylabel("Número de comparaciones")
                ax.tick_params(axis="x", labelrotation=0)

                for barra, valor in zip(barras, comparaciones):
                    ax.text(
                        barra.get_x() + barra.get_width() / 2,
                        barra.get_height(),
                        str(valor),
                        ha="center",
                        va="bottom"
                    )

                fig.tight_layout()

                canvas = FigureCanvasTkAgg(fig, master=chart)
                canvas.draw()
                canvas.get_tk_widget().pack(
                    fill="both",
                    expand=True
                )

            elif not codigo and not cliente and not ciudad:
                t.insert("end", "Ingrese un criterio para realizar la búsqueda.")

        self._boton(
            f,
            "Buscar + Comparar",
            buscar
        ).grid(row=0, column=6, padx=15)

    ######

    # ----- P3 - TAL CUAL (SE REEMPLAZO)
        # ----- P3 - ORDENAMIENTO Y COMPARACION -----
    def show_p3(self):
        self._limpiar()
        self._titulo_pantalla(
            "P3: Ordenamiento Visual - Comparación de Algoritmos"
        )

        # Grafico de barras
        canvas = tk.Canvas(
            self.content,
            width=800,
            height=300,
            bg=COLOR_BLANCO,
            bd=1,
            relief="solid",
            highlightbackground=COLOR_NEGRO
        )
        canvas.pack(pady=10)

        # Area de resultados
        t = scrolledtext.ScrolledText(
            self.content,
            font=("Consolas", 9),
            height=9,
            bg=COLOR_BLANCO,
            fg=COLOR_NEGRO
        )
        t.pack(fill="x", pady=5)

        # Dibujar los pedidos
        def dibujar_barras(lista, color=COLOR_AMARILLO):
            canvas.delete("all")

            if not lista:
                canvas.create_text(
                    400, 140,
                    text="No hay pedidos registrados",
                    font=("Segoe UI", 12, "bold"),
                    fill=COLOR_NEGRO
                )
                return

            max_c = max(p["Costo"] for p in lista)

            if max_c <= 0:
                max_c = 1

            ancho = 700 / len(lista)

            for i, p in enumerate(lista):
                altura = (p["Costo"] / max_c) * 230
                x = i * ancho + 25

                canvas.create_rectangle(
                    x,
                    260 - altura,
                    x + ancho - 5,
                    260,
                    fill=color,
                    outline=COLOR_NEGRO
                )

                canvas.create_text(
                    x + ancho / 2 - 2,
                    275,
                    text=p["Codigo"],
                    font=("Segoe UI", 7),
                    angle=90,
                    fill=COLOR_NEGRO
                )

                canvas.create_text(
                    x + ancho / 2 - 2,
                    250 - altura,
                    text=str(p["Costo"]),
                    font=("Segoe UI", 7, "bold"),
                    fill=COLOR_NEGRO
                )

            canvas.create_text(
                400, 15,
                text="Pedidos ordenados por costo de envio",
                font=("Segoe UI", 11, "bold"),
                fill=COLOR_NEGRO
            )

        # Mostrar resultados individuales
        def mostrar_resultado(nombre, resultado, comparaciones):
            t.delete("1.0", "end")

            t.insert("end", f"ALGORITMO: {nombre}\n")
            t.insert("end", "=" * 55 + "\n")
            t.insert(
                "end",
                f"Comparaciones realizadas: {comparaciones}\n"
            )
            t.insert("end", "Complejidad temporal: O(n²)\n\n")
            t.insert("end", "PEDIDOS ORDENADOS POR COSTO:\n\n")

            for p in resultado:
                t.insert(
                    "end",
                    f'{p["Codigo"]} | {p["Cliente"]} | '
                    f'S/. {p["Costo"]:.2f}\n'
                )

            dibujar_barras(resultado)

        # Ejecutar un algoritmo individual
        def ordenar(metodo):
            pedidos = get_all()

            if not pedidos:
                messagebox.showinfo(
                    "Ordenamiento",
                    "No hay pedidos registrados."
                )
                return

            if metodo == "burbuja":
                resultado, comparaciones, pasos = ordenar_burbuja(pedidos)

                def animar(indice=0):
                    if indice < len(pasos):
                        temporal = [
                            {"Codigo": f"P{i}", "Costo": costo}
                            for i, costo in enumerate(pasos[indice])
                        ]

                        dibujar_barras(temporal, COLOR_AMARILLO)

                        self.root.after(
                            100,
                            lambda: animar(indice + 1)
                        )
                    else:
                        mostrar_resultado(
                            "Ordenamiento Burbuja",
                            resultado,
                            comparaciones
                        )

                animar()

            elif metodo == "seleccion":
                resultado, comparaciones = ordenar_seleccion(pedidos)

                mostrar_resultado(
                    "Ordenamiento por Seleccion",
                    resultado,
                    comparaciones
                )

            elif metodo == "insercion":
                resultado, comparaciones = ordenar_insercion(pedidos)

                mostrar_resultado(
                    "Ordenamiento por Insercion",
                    resultado,
                    comparaciones
                )

        # Comparar los tres algoritmos
        def comparar_todos():
            pedidos = get_all()

            if not pedidos:
                messagebox.showinfo(
                    "Comparacion",
                    "No hay pedidos registrados."
                )
                return

            burbuja, c_burbuja, pasos = ordenar_burbuja(pedidos)
            seleccion, c_seleccion = ordenar_seleccion(pedidos)
            insercion, c_insercion = ordenar_insercion(pedidos)

            t.delete("1.0", "end")

            t.insert("end", "COMPARACION DE LOS TRES ALGORITMOS\n")
            t.insert("end", "=" * 60 + "\n\n")

            t.insert(
                "end",
                f"Burbuja:   {c_burbuja} comparaciones - O(n²)\n"
            )

            t.insert(
                "end",
                f"Seleccion: {c_seleccion} comparaciones - O(n²)\n"
            )

            t.insert(
                "end",
                f"Insercion: {c_insercion} comparaciones - O(n²)\n"
            )

            t.insert("end", "\nPEDIDOS ORDENADOS POR COSTO:\n\n")

            for p in insercion:
                t.insert(
                    "end",
                    f'{p["Codigo"]} | {p["Cliente"]} | '
                    f'S/. {p["Costo"]:.2f}\n'
                )

            dibujar_barras(insercion, COLOR_NEGRO)

            # Verificar que los tres algoritmos obtuvieron el mismo orden
            orden_burbuja = [p["Codigo"] for p in burbuja]
            orden_seleccion = [p["Codigo"] for p in seleccion]
            orden_insercion = [p["Codigo"] for p in insercion]

            if (
                orden_burbuja == orden_seleccion
                == orden_insercion
            ):
                t.insert(
                    "end",
                    "\nVerificacion: Los tres algoritmos "
                    "obtuvieron el mismo orden."
                )
            else:
                t.insert(
                    "end",
                    "\nAdvertencia: Los resultados presentan diferencias."
                )

        # Botones
        bf = tk.Frame(self.content, bg=COLOR_FONDO)
        bf.pack(pady=8)

        self._boton(
            bf,
            "Burbuja Animada",
            lambda: ordenar("burbuja")
        ).pack(side="left", padx=5)

        self._boton(
            bf,
            "Seleccion",
            lambda: ordenar("seleccion"),
            bg=COLOR_NEGRO,
            fg=COLOR_AMARILLO
        ).pack(side="left", padx=5)

        self._boton(
            bf,
            "Insercion",
            lambda: ordenar("insercion"),
            bg=COLOR_BLANCO,
            fg=COLOR_NEGRO
        ).pack(side="left", padx=5)

        self._boton(
            bf,
            "Comparar los 3 algoritmos",
            comparar_todos,
            bg="#158645",
            fg=COLOR_BLANCO
        ).pack(side="left", padx=5)

        # Mostrar pedidos al ingresar al modulo
        dibujar_barras(get_all())

    # ----- P4 - TAL CUAL -----
    def show_p4(self):
        self._limpiar()
        self._titulo_pantalla("P4: Billetes - Algoritmo Voraz UPN")
        f = tk.Frame(self.content, bg=COLOR_BLANCO); f.pack(fill="x", pady=10)
        self._label(f, "Monto S/.", size=12).pack(side="left", padx=10)
        e = tk.Entry(f, font=("Segoe UI", 14), width=10); e.insert(0, "380"); e.pack(side="left", pady=10)
        canvas = tk.Canvas(self.content, width=800, height=250, bg=COLOR_CREMA, bd=1, relief="solid", highlightbackground=COLOR_NEGRO); canvas.pack(pady=10, fill="x")
        t = tk.Label(self.content, text="", bg=COLOR_FONDO, fg=COLOR_NEGRO, font=("Consolas", 11), justify="left"); t.pack()
        def dibujar_billetes(monto):
            canvas.delete("all"); res = calcular_billetes_voraz(monto); x = 20
            colores = {200: COLOR_AMARILLO, 100: "#FFC933", 50: COLOR_CREMA, 20: COLOR_NEGRO, 10: COLOR_BLANCO}
            for billete, cant in res.items():
                for _ in range(cant):
                    color = colores[billete]
                    texto_color = COLOR_NEGRO if billete != 20 else COLOR_AMARILLO
                    canvas.create_rectangle(x, 20, x+80, 80, fill=color, outline=COLOR_NEGRO, width=2)
                    canvas.create_text(x+40, 50, text=f"S/.{billete}", font=("Segoe UI", 10, "bold"), fill=texto_color); x += 90
            t.config(text=f"S/.{monto} -> {res} = {sum(res.values())} billetes\n380=5 billetes, 670=5, 920=6")
        def run():
            try: m = int(e.get())
            except Exception: m = 380
            dibujar_billetes(m)
        self._boton(f, "💵 Calcular", run).pack(side="left", padx=15)
        dibujar_billetes(380)

    # ----- P5 - TAL CUAL -----
    def show_p5(self):
        self._limpiar()
        self._titulo_pantalla("P5: Mapa - Ruta y MST UPN")
        top = tk.Frame(self.content, bg=COLOR_BLANCO); top.pack(fill="x", pady=10)
        self._label(top, "Origen:").pack(side="left", padx=10)
        cb1 = ttk.Combobox(top, values=list(GRAFO.keys()), width=12); cb1.set("Lima"); cb1.pack(side="left")
        self._label(top, "Destino:").pack(side="left", padx=10)
        cb2 = ttk.Combobox(top, values=list(GRAFO.keys()), width=12); cb2.set("Cusco"); cb2.pack(side="left")
        info = tk.Frame(self.content, bg=COLOR_BLANCO); info.pack(fill="x", pady=5)
        self.lbl_ruta = tk.Label(info, text="Ruta: -", bg=COLOR_BLANCO, fg=COLOR_NEGRO, font=("Segoe UI", 11, "bold"), anchor="w"); self.lbl_ruta.pack(fill="x", padx=10)
        self.lbl_dist = tk.Label(info, text="Distancia total: -", bg=COLOR_BLANCO, fg=COLOR_NEGRO, font=("Segoe UI", 10), anchor="w"); self.lbl_dist.pack(fill="x", padx=10)
        self.lbl_pasos = tk.Label(info, text="Pasos: -", bg=COLOR_BLANCO, fg=COLOR_NEGRO, font=("Segoe UI", 10), anchor="w"); self.lbl_pasos.pack(fill="x", padx=10)
        self.lbl_mst = tk.Label(info, text="MST: -", bg=COLOR_BLANCO, fg=COLOR_NEGRO, font=("Segoe UI", 10, "bold"), anchor="w"); self.lbl_mst.pack(fill="x", padx=10)
        canvas = tk.Canvas(self.content, width=600, height=400, bg=COLOR_CREMA, bd=0, highlightthickness=1, highlightbackground=COLOR_NEGRO); canvas.pack(pady=10)
        def dibujar(ruta=None, mst=None):
            canvas.delete("all")
            for u in GRAFO:
                for v, c in GRAFO[u].items():
                    if u < v:
                        x1, y1 = COORDS[u]; x2, y2 = COORDS[v]
                        canvas.create_line(x1, y1, x2, y2, fill="#999999", width=2)
            if mst:
                for u, v, c in mst:
                    x1, y1 = COORDS[u]; x2, y2 = COORDS[v]
                    canvas.create_line(x1, y1, x2, y2, fill=COLOR_NEGRO, width=4)
            if ruta:
                for i in range(len(ruta)-1):
                    u, v = ruta[i], ruta[i+1]; x1, y1 = COORDS[u]; x2, y2 = COORDS[v]
                    canvas.create_line(x1, y1, x2, y2, fill=COLOR_AMARILLO, width=5, dash=(5, 3))
            for ciudad, (x, y) in COORDS.items():
                canvas.create_oval(x-18, y-18, x+18, y+18, fill=COLOR_NEGRO, outline=COLOR_AMARILLO, width=3)
                canvas.create_text(x, y, text=ciudad[:3], fill=COLOR_AMARILLO, font=("Segoe UI", 8, "bold"))
        def calcular():
            ruta = buscar_ruta_bfs(cb1.get(), cb2.get()); mst, tot = calcular_mst_prim(); dibujar(ruta, mst)
            if ruta:
                costo = sum(GRAFO[ruta[i]][ruta[i+1]] for i in range(len(ruta)-1))
                self.lbl_ruta.config(text=f"✅ Ruta encontrada: {' -> '.join(ruta)}")
                self.lbl_dist.config(text=f"📏 Distancia total: {costo} km")
                self.lbl_pasos.config(text=f"👣 Pasos: {len(ruta)-1} ciudades intermedias")
                self.lbl_mst.config(text=f"🌳 MST Prim costo mínimo total: {tot} km")
            else:
                self.lbl_ruta.config(text="❌ No hay ruta")
        self._boton(top, "▶ Calcular Ruta", calcular).pack(side="left", padx=20)
        dibujar()

    # ----- P6 - TAL CUAL -----
    def show_p6(self):
        self._limpiar()
        self._titulo_pantalla("P6: 8 Reinas Interactiva - UPN")
        self.reina_board = [[0]*8 for _ in range(8)]
        canvas = tk.Canvas(self.content, width=360, height=360, bg=COLOR_BLANCO, bd=2, relief="solid", highlightbackground=COLOR_NEGRO); canvas.pack(pady=10)
        info = tk.Label(self.content, text="Haz click para colocar una reina. Si hay conflicto se marca.", bg=COLOR_AMARILLO, fg=COLOR_NEGRO, font=("Segoe UI", 10, "bold"), padx=10, pady=5); info.pack(fill="x", pady=5)
        def dibujar():
            canvas.delete("all"); sz = 45
            for r in range(8):
                for c in range(8):
                    col = COLOR_AMARILLO if (r+c) % 2 == 0 else COLOR_NEGRO
                    if self.reina_board[r][c] == 1:
                        conflicto = any(self.reina_board[i][j] == 1 and (i != r or j != c) and (i == r or j == c or abs(i-r) == abs(j-c)) for i in range(8) for j in range(8))
                        if conflicto: col = "#FF6B6B"
                    canvas.create_rectangle(c*sz, r*sz, (c+1)*sz, (r+1)*sz, fill=col, outline=COLOR_BLANCO)
                    if self.reina_board[r][c] == 1:
                        color_reina = COLOR_NEGRO if (r+c) % 2 == 0 else COLOR_AMARILLO
                        canvas.create_text(c*sz+22, r*sz+22, text="♛", font=("Arial", 22), fill=color_reina)
        def click(event):
            sz = 45; c, r = event.x//sz, event.y//sz
            if 0 <= r < 8 and 0 <= c < 8:
                self.reina_board[r][c] = 0 if self.reina_board[r][c] == 1 else 1
                dibujar()
                total = sum(sum(row) for row in self.reina_board)
                info.config(text=f"Reinas colocadas: {total}/8 - Si esta rojo hay conflicto")
        def resolver_auto():
            def seguro(tab, fila, col):
                return all(tab[i] != col and abs(tab[i]-col) != abs(i-fila) for i in range(fila))
            def bt(fila, tab):
                if fila == 8: return True
                for col in range(8):
                    if seguro(tab, fila, col):
                        tab[fila] = col
                        if bt(fila+1, tab): return True
                        tab[fila] = -1
                return False
            tab = [-1]*8; bt(0, tab)
            self.reina_board = [[0]*8 for _ in range(8)]
            for r, c in enumerate(tab):
                if c != -1: self.reina_board[r][c] = 1
            dibujar(); info.config(text=f"✅ Solución automática: {tab} - 92 soluciones posibles")
        def limpiar():
            self.reina_board = [[0]*8 for _ in range(8)]; dibujar(); info.config(text="Tablero limpio")
        canvas.bind("<Button-1>", click); dibujar()
        bf = tk.Frame(self.content, bg=COLOR_FONDO); bf.pack()
        self._boton(bf, "🧹 Limpiar", limpiar, bg=COLOR_BLANCO, fg=COLOR_NEGRO).pack(side="left", padx=5)
        self._boton(bf, "🤖 Resolver Automático", resolver_auto).pack(side="left", padx=5)
