# Formularios e informes para agregar en Access (Windows)

El .accdb trae tablas, llaves, relaciones y datos. Lo que NO
trae — a propósito — son formularios e informes: Access no se
puede fabricar desde Linux, y un formulario inventado en un
script no sería más que un marcador vacío. Esta guía dice qué
crear en Access en Windows, sobre qué tabla o consulta, y con
qué campos. Tiempo estimado: 30–45 minutos.

## Formularios

### 1. Captura de precios (el formulario de trabajo diario)

- **Origen:** tabla `precios` (o mejor: una consulta que una
  `precios` con `tiendas`, `productos` y `presentaciones` para
  mostrar nombres en lugar de ids).
- **Para qué:** capturar a mano el precio de un producto en una
  tienda cuando PROFECO publique la semana siguiente y Wembley
  quiera agregar los datos sin reconstruir todo el .accdb.
- **Campos:** tienda (desplegable desde `tiendas`, que muestre
  `nombre_comercial` y guarde `id_tienda`), producto
  (desplegable desde `productos`), presentación (desplegable
  desde `presentaciones`, filtrado por el producto elegido),
  semana (texto, formato `aaaa-mm-dd` del lunes, p. ej.
  `2026-11-02`), precio_mediana, precio_min, precio_max,
  n_observaciones.
- **Reglas:** `precio_mediana` entre `precio_min` y
  `precio_max`; `n_observaciones` entre 1 y 5 (días de la
  semana); `precio_por_unidad` NO se captura: se calcula solo
  como `precio_mediana / tamano` de la presentación (ponerlo
  como campo calculado en el formulario).
- **Después de capturar:** recalcular `canasta_tienda_semana`
  para esa tienda y semana (consulta de actualización o
  reconstruir con `src/ingest.py` si se agregaron muchas filas).

### 2. Alta de tienda

- **Origen:** tabla `tiendas`.
- **Para qué:** dar de alta un establecimiento nuevo que aparezca
  en el monitoreo (una sucursal nueva, un mercado).
- **Campos:** cadena_comercial (desplegable con las existentes),
  nombre_comercial, direccion, giro (desplegable),
  estado y municipio (desplegables desde `ciudades`; si la
  ciudad no existe, darla de alta primero en la tabla
  `ciudades`), latitud, longitud.
- **Regla:** antes de guardar, buscar si ya existe una tienda
  con el mismo nombre y dirección: la clave de tienda es
  cadena + nombre + dirección + municipio + estado, y un
  duplicado partiría la canasta en dos.

### 3. Consulta de precio por producto (solo lectura)

- **Origen:** consulta `01_precio_promedio_producto_ciudad`.
- **Para qué:** responder «¿cuánto cuesta el kilo de jitomate en
  Guadalajara esta semana?» sin abrir la tabla de 44,506 filas.
- **Campos de filtro (encabezado del formulario):** producto
  (desplegable) y estado/municipio. El detalle muestra el precio
  promedio, mínimo y máximo por unidad y en cuántas tiendas se
  midió.

## Informes

### 1. Reporte de canasta por ciudad (el informe principal)

- **Origen:** consulta `02_costo_canasta_tienda_ciudad` (o la
  hoja «Canasta por ciudad» del Excel).
- **Agrupar por:** estado, luego municipio.
- **Mostrar por tienda:** cadena, nombre, dirección, costo de la
  canasta. Al pie de cada ciudad: costo promedio, mínimo y
  máximo; al pie del informe: costo promedio nacional y número
  de canastas completas.
- **Orden:** costo ascendente dentro de cada ciudad, para que la
  tienda más barata salga primero.

### 2. Ranking nacional de tiendas más baratas

- **Origen:** consulta `03_ranking_tiendas_mas_baratas`.
- **Mostrar:** posición (1, 2, 3…), estado, municipio, cadena,
  tienda, costo, ahorro frente a la más cara.
- **Para qué:** la respuesta de una línea a «¿dónde conviene
  comprar la canasta esta semana?».

### 3. Variación semanal de precios

- **Origen:** consulta `04_variacion_semanal_precios`.
- **Mostrar:** producto, precio promedio semana anterior, precio
  promedio esta semana, diferencia en pesos y variación %.
- **Formato:** la variación % en rojo si sube más de 5% y en
  verde si baja; el jitomate subió 9.82% entre el 19–23 y el
  26–30 de octubre de 2026, y es el tipo de salto que este
  informe tiene que gritar.

## Consultas guardadas (crearlas en Access con el SQL de `queries/`)

En Access: Crear → Diseño de consulta → cerrar el cuadro de
tablas → vista SQL → pegar el contenido del archivo → guardar
con el nombre del archivo (sin `.sql`). Los 4 archivos usan SQL
estándar válido en Access; la única diferencia es la consulta
03, donde para ver solo las 10 primeras se cambia la primera
línea a `SELECT TOP 10`.
