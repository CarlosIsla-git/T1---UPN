"""Informe técnico reproducible, con resultados calculados desde los pedidos."""
from pathlib import Path
from xml.sax.saxutils import escape
from algoritmos import *

def contenido(pedidos):
    ordered=sorted(pedidos,key=lambda p:p['Codigo'].upper())
    code=ordered[len(ordered)//2]['Codigo'] if ordered else 'SIN_PEDIDOS'
    searches=[buscar_lineal(ordered,code),buscar_lineal_acotada(ordered,code,0,len(ordered)-1),buscar_binaria_iterativa(ordered,code),buscar_binaria_recursiva(ordered,code,0,len(ordered)-1)]
    sorts=[ordenar_burbuja(pedidos),ordenar_seleccion(pedidos),ordenar_insercion(pedidos)]
    mst,total=calcular_mst_prim();route=buscar_ruta_bfs('Lima','Cusco');queens=resolver_reinas()
    return [
      ('Objetivo y problemática','UPN Cargo requiere gestionar pedidos y comparar estrategias de búsqueda, ordenamiento y optimización. El sistema integra registros, búsqueda, ordenamiento, viáticos, grafos y backtracking en una aplicación Python con Tkinter y SQLite. El objetivo es justificar cada técnica y sus límites mediante resultados reproducibles.'),
      ('1. Tipos estructurados, registros y cadenas',f'Se dispone de {len(pedidos)} pedidos. Cada registro utiliza los campos Codigo, Cliente, Ciudad, Peso, Prioridad y Costo. La base inicial contiene 15 pedidos; las operaciones posteriores pueden cambiar ese total. Los diccionarios describen campos heterogéneos con claves legibles y evitan depender de índices posicionales. Los pedidos se recuperan como una lista de diccionarios: acceder a un campo por clave es O(1) promedio, pero localizar un pedido en esa lista requiere una búsqueda. El filtro de cliente compara una subcadena sin distinguir mayúsculas. Recorre n registros y su costo también depende de la longitud de los nombres.'),
      ('2. Búsquedas por código',f'Caso reproducible: {code}. Pedidos examinados: '+', '.join(f'{name}: {r[1]}' for name,r in zip(['lineal','lineal acotada (intervalo completo)','binaria iterativa','binaria recursiva'],searches))+'. La lineal tiene peor caso O(n); la acotada O(k), donde k es el tamaño del intervalo, y O(n) si abarca toda la lista. Las binarias requieren orden por código y tienen O(log n); la versión recursiva utiliza O(log n) de pila. Para 10 000 registros ordenados, ambas binarias examinan como máximo 14 posiciones frente a 10 000 de la lineal. Ordenar previamente cuesta O(n log n), por lo que para una sola consulta sobre datos sin ordenar la lineal puede ser preferible. La interfaz permite elegir un intervalo real; un pedido fuera de él se informa como no encontrado en ese intervalo.'),
      ('3. Ordenamiento por costo',', '.join(f'{name}: {r[1]} comparaciones' for name,r in zip(['Burbuja','Selección','Inserción'],sorts))+'. Los tres ordenan de menor a mayor por Costo. Burbuja sin corte temprano y selección ejecutan n(n-1)/2 comparaciones. Inserción depende del orden inicial y puede aproximarse a O(n) con datos ya ordenados; suele ser adecuada para conjuntos pequeños o casi ordenados. El peor caso de los tres es O(n²), su principal limitación con grandes volúmenes. Se recomienda O(n log n) para escalar. Selección no es estable: diferentes posiciones de pedidos con igual costo no implican un resultado incorrecto.'),
      ('4. Estrategia voraz para viáticos','Denominaciones: S/ 200, 100, 50, 20 y 10. Se asume disponibilidad ilimitada. '+ '; '.join(f'S/ {n}: '+', '.join(f'{c} x S/ {b}' for b,c in calcular_billetes_voraz(n).items())+f' = {sum(calcular_billetes_voraz(n).values())} billetes' for n in [380,670,920])+'. Se elige el mayor billete posible para reducir el saldo con pocas unidades. En este sistema los montos representables son múltiplos de 10. Se rechazan montos negativos, fraccionarios o no representables. La estrategia no garantiza óptimo para cualquier conjunto: con [1,3,4] y monto 6, el voraz usa 4+1+1, pero 3+3 requiere solo dos monedas. Con d denominaciones, el cálculo es O(d).'),
      ('5. Ruta y árbol de recubrimiento mínimo',f"El grafo no dirigido representa seis ciudades con pesos académicos en km. BFS encuentra {' → '.join(route)}: {sum(GRAFO[a][b] for a,b in zip(route,route[1:]))} km. Minimiza el número de tramos, no la distancia. Prim obtiene {len(mst)} conexiones por {total} km: "+'; '.join(f'{a} - {b}: {c} km' for a,b,c in mst)+'. El MST reduce la suma de conexiones necesaria para mantener todos los centros conectados; no optimiza por sí solo cada entrega ni considera capacidad, tráfico u horarios. La geometría geográfica es de Natural Earth, distribuida por datasets/geo-countries; los pesos pertenecen al caso del proyecto. Esta implementación de BFS almacena rutas en la cola; Prim revisa aristas repetidamente, con cota O(VE).'),
      ('6. Backtracking: ocho reinas',f'Se calcularon {len(queens)} configuraciones distintas, incluyendo simetrías. Primera solución, columnas por fila (base 1): '+', '.join(str(x+1) for x in queens[0])+'. El algoritmo coloca una reina por fila, descarta columnas y diagonales ocupadas, y retrocede cuando ninguna columna es válida. Después de hallar una solución continúa explorando las demás. La poda evita expandir estados inválidos frente a una enumeración exhaustiva simple. Sus desventajas son un crecimiento combinatorio y el costo de almacenar todas las soluciones. El árbol de candidatos tiene escala factorial; las validaciones añaden trabajo por estado. La pila usa O(n), además de las soluciones. Se utiliza como analogía de asignación sin conflictos, no como simulador real de horarios.'),
      ('Conclusiones y recomendaciones','La elección del algoritmo depende del tamaño, orden previo y restricciones de los datos. La comparación debe separar el costo de preparar datos del costo de buscar. El sistema integra los seis ejercicios y permite observar resultados calculados. Se recomienda mantener evidencias de ejecución, respaldar SQLite, utilizar cuentas individuales, distinguir los pesos académicos de distancias reales y elegir algoritmos O(n log n) para ordenar volúmenes grandes.'),
      ('Referencias y alcance','Consigna Evaluación T1, Análisis de algoritmos y estrategias de programación, UPN, 03/11/2026. Imagen educativa de billetes: Infobae, 08/11/2024, imagen de la nueva familia BCRP. Mapa: https://github.com/datasets/geo-countries (Natural Earth). Los resultados de este documento se calculan con los pedidos existentes al momento de exportar.')
    ]

def generar(path,pedidos):
    sections=contenido(pedidos)
    if Path(path).suffix.lower()=='.docx':
        from docx import Document
        from docx.shared import Pt,RGBColor
        doc=Document();doc.styles['Normal'].font.name='Calibri';doc.styles['Normal'].font.size=Pt(11)
        doc.add_heading('UPN CARGO S.A.C.',0);doc.add_paragraph('TRABAJO T1 UPN · GRUPO 09 · INFORME TÉCNICO')
        for title,text in sections:doc.add_heading(title,1);doc.add_paragraph(text)
        doc.save(path)
    elif Path(path).suffix.lower()=='.pdf':
        from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_JUSTIFY
        styles=getSampleStyleSheet();styles['Heading1'].textColor=colors.HexColor('#20252D');styles['BodyText'].leading=16;styles['BodyText'].alignment=TA_JUSTIFY
        story=[Paragraph('UPN CARGO S.A.C.',styles['Title']),Paragraph('TRABAJO T1 UPN | GRUPO 09 | INFORME TÉCNICO',styles['Heading2']),Spacer(1,16)]
        for title,text in sections:
            story.extend([Paragraph(escape(title),styles['Heading1']),Paragraph(escape(text.replace('→',' - ')),styles['BodyText']),Spacer(1,12)])
        def footer(canvas,doc):
            canvas.setStrokeColor(colors.HexColor('#FFB900'));canvas.line(42,38,553,38);canvas.setFont('Helvetica',8);canvas.drawString(42,25,'UPN Cargo | Análisis de algoritmos');canvas.drawRightString(553,25,f'Página {doc.page}')
        SimpleDocTemplate(str(path),rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=52).build(story,onFirstPage=footer,onLaterPages=footer)
    else:raise ValueError('Seleccione PDF o DOCX.')
