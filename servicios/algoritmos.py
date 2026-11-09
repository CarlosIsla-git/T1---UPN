from collections import deque
from datos.configuracion import BILLETES, GRAFO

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
        if pedido["Codigo"].upper() == codigo_buscado.upper():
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

        if lista_pedidos[i]["Codigo"].upper() == codigo_buscado.upper():
            return lista_pedidos[i], comparaciones

    return None, comparaciones

def buscar_binaria_iterativa(lista_ordenada, codigo_buscado):
    """P2 Binaria O(log n). Requiere lista ordenada por Codigo."""
    izq, der, comparaciones = 0, len(lista_ordenada) - 1, 0
    while izq <= der:
        comparaciones += 1
        medio = (izq + der) // 2
        if lista_ordenada[medio]["Codigo"].upper() == codigo_buscado.upper():
            return lista_ordenada[medio], comparaciones
        elif lista_ordenada[medio]["Codigo"].upper() < codigo_buscado.upper():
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
    if lista_ordenada[medio]["Codigo"].upper() == codigo_buscado.upper():
        return lista_ordenada[medio], comparaciones
    elif lista_ordenada[medio]["Codigo"].upper() < codigo_buscado.upper():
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
    if not isinstance(monto, int) or monto < 0 or monto % 10:
        raise ValueError("Ingrese un monto entero no negativo y múltiplo de 10.")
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



def resolver_reinas():
    """Enumera todas las configuraciones válidas mediante poda y retroceso."""
    soluciones = []
    def explorar(tab):
        fila = len(tab)
        if fila == 8:
            soluciones.append(tuple(tab))
            return
        for col in range(8):
            if all(col != c and abs(col-c) != fila-i for i,c in enumerate(tab)):
                explorar(tab + [col])
    explorar([])
    return soluciones

def pasos_ordenamiento(pedidos, metodo):
    """Generador incremental: conserva identidad, emite comparaciones y cambios."""
    lista=[p.copy() for p in pedidos];comparaciones=0
    def estado(indices,mensaje):return [p.copy() for p in lista],comparaciones,indices,mensaje
    if metodo=='Burbuja':
        for i in range(len(lista)):
            for j in range(len(lista)-i-1):
                comparaciones+=1
                yield estado((j,j+1),'Comparando pedidos adyacentes')
                if lista[j]['Costo']>lista[j+1]['Costo']:
                    lista[j],lista[j+1]=lista[j+1],lista[j]
                    yield estado((j,j+1),'Intercambio de posiciones')
    elif metodo=='Selección':
        for i in range(len(lista)-1):
            menor=i
            for j in range(i+1,len(lista)):
                comparaciones+=1
                if lista[j]['Costo']<lista[menor]['Costo']:menor=j
                yield estado((menor,j),'Buscando el menor costo')
            if i!=menor:
                lista[i],lista[menor]=lista[menor],lista[i]
                yield estado((i,menor),'Colocando el mínimo en su posición')
    elif metodo=='Inserción':
        for i in range(1,len(lista)):
            j=i
            while j>0:
                comparaciones+=1
                yield estado((j-1,j),'Comparando con el tramo ordenado')
                if lista[j-1]['Costo']<=lista[j]['Costo']:break
                lista[j-1],lista[j]=lista[j],lista[j-1];j-=1
                yield estado((j,j+1),'Insertando en el tramo ordenado')
    else:raise ValueError('Método desconocido')
    yield estado((),'Ordenamiento completado')
