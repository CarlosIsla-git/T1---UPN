# Trabajo T1 UPN

Aplicación de escritorio para UPN Cargo S.A.C., desarrollada en Python y Tkinter.

## Inicio

```bat
py -3.13 -m pip install -r requirements.txt
py -3.13 main.py
```

También puede ejecutarse el archivo `INICIAR.cmd`. Usa el lanzador de Python o la instalación Python313 del usuario.

Cuenta inicial: **admin / admin**. Se crea una sola vez en `datos/usuarios.db`, con contraseña derivada usando PBKDF2-HMAC-SHA256 y sal aleatoria. Administre cuentas desde Gestión de usuarios. El operador accede a las seis actividades; la administración de cuentas verifica el rol también en persistencia. La autenticación es local, no un servicio multiusuario de red.

## Ramas

- `main`: versión original, commit 9f4342f.
- `DEV`: rediseño y funcionalidades T1.

## Funcionalidades

1. Pedidos: alta, edición, eliminación confirmada, filtro por nombre, métricas y exportación con selector de destino PDF/DOCX.
2. Búsqueda: cuatro algoritmos, pestañas de gráfico y resultados, intervalo acotado y comparación de pedidos examinados.
3. Ordenamiento: burbuja, selección e inserción, animación paso a paso, pausa, velocidad ajustable, valores sobre las barras y comparación.
4. Voraz: casos 380, 670 y 920, desglose de las cinco denominaciones e imagen referencial.
5. Grafos: mapa del Perú, BFS, Prim, leyenda y controles laterales. Pesos académicos, no mediciones de carreteras.
6. Reinas: tablero interactivo y enumeración de las 92 soluciones.

`datos/pedidos.db` conserva los datos existentes. Su ubicación es relativa al archivo del programa, no al directorio desde donde se ejecuta. `datos/usuarios.db` se genera localmente y no se versiona. Las contraseñas no se almacenan en texto plano.

## Validación

```bat
py -3.13 -m unittest discover -s tests -v
```

## Recursos

- Billetes: imagen de la nueva familia BCRP publicada por Infobae, https://www.infobae.com/peru/2024/11/08/bcrp-redujo-la-tasa-de-interes-de-referencia-a-5/ (08/11/2024). Uso educativo; la imagen no se presenta como recurso de autoría propia.
- Geometría Perú: Natural Earth, https://github.com/datasets/geo-countries, datos de dominio público. Coordenadas de ciudades aproximadas para visualización.
- Ilustración del camión: dibujo vectorial en Canvas, creado para esta interfaz.

El botón Informe imprime el estado actual de Gestión de pedidos: indicadores generales, filtro de cliente, lista filtrada completa (incluye filas fuera del área de desplazamiento), subtotales, total general, usuario y fecha de Lima. Exporta PDF horizontal o Word; no genera el informe técnico académico.

Las tablas comparten cabecera oscura, filas alternadas, etiquetas de prioridad/estado, selección por clic o teclado y resumen fijo. El total general de pedidos incluye todos los registros aunque se filtre por cliente.

## Organización de archivos

- `main.py`: punto de entrada; `INICIAR.cmd` inicia la aplicación.
- `vistas/app.py`: ventanas, navegación y módulos de la interfaz.
- `vistas/tablas.py`: componente visual compartido de tablas.
- `modelos/entidades.py`: clases Pedido, Persona y Cliente.
- `datos/database.py`: acceso a SQLite y autenticación.
- `datos/configuracion.py`: constantes y grafo académico.
- `datos/iniciales.py`: pedidos iniciales para una base nueva.
- `datos/pedidos.db`: base de pedidos existente.
- `datos/usuarios.db`: cuentas locales; excluida de Git.
- `servicios/algoritmos.py`: búsquedas, ordenamientos, grafos y backtracking.
- `servicios/informes.py`: exportación del estado de pedidos.
- `assets/`: imágenes y mapa.
- `tests/`: pruebas automáticas y de interfaz.
- `output/`: archivos temporales de verificación; excluidos de Git.

Ejecutar siempre `main.py` desde la raíz del proyecto (o `INICIAR.cmd`); los módulos internos se importan como paquetes.
