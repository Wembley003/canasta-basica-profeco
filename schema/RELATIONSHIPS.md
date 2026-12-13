# Relaciones entre tablas

Las 6 tablas del .accdb forman un modelo en estrella con la
canasta en el centro: `precios` y `canasta_tienda_semana` son las
tablas de hechos (lo que se midió cada semana) y `productos`,
`presentaciones`, `tiendas` y `ciudades` son las dimensiones (lo
que describe cada medición). Las relaciones YA ESTÁN CREADAS en
el .accdb con integridad referencial (las crea
`access/AccessBuilder.java` desde `access/schema.txt`); este
archivo es el mapa para leerlas en la ventana Relaciones de
Access y para verificarlas.

```
ciudades 1───∞ tiendas 1───∞ precios ∞───1 productos
                   │                    │
                   │                    └───∞ presentaciones
                   │                         (precios ∞───1)
                   └───∞ canasta_tienda_semana
```

| Relación | Padre (1) | Hija (∞) | Nombre en Access |
|---|---|---|---|
| presentaciones → productos | productos.id_producto | presentaciones.id_producto | presentaciones_productos |
| tiendas → ciudades | ciudades.id_ciudad | tiendas.id_ciudad | tiendas_ciudades |
| precios → tiendas | tiendas.id_tienda | precios.id_tienda | precios_tiendas |
| precios → productos | productos.id_producto | precios.id_producto | precios_productos |
| precios → presentaciones | presentaciones.id_presentacion | precios.id_presentacion | precios_presentaciones |
| canasta_tienda_semana → tiendas | tiendas.id_tienda | canasta_tienda_semana.id_tienda | canasta_tiendas |

## Llaves primarias

| Tabla | Llave primaria |
|---|---|
| productos | id_producto |
| presentaciones | id_presentacion |
| ciudades | id_ciudad |
| tiendas | id_tienda |
| precios | id_precio |
| canasta_tienda_semana | id_canasta_tienda |

## Reglas que impone la integridad referencial

- No se puede borrar un producto que tenga presentaciones o
  precios, ni una tienda que tenga precios o canastas, ni una
  ciudad que tenga tiendas. Access lo impide con un mensaje; hay
  que borrar primero las filas hijas.
- No se puede insertar un precio con un `id_tienda`,
  `id_producto` o `id_presentacion` que no exista: la foránea
  tiene que apuntar a una fila real.
- No hay borrado ni actualización en cascada: a propósito. Si
  Wembley agrega un mes nuevo de datos, que lo haga con
  `src/ingest.py` y reconstruya el .accdb; el borrado en cascada
  es una forma rápida de perder una semana entera de precios por
  un clic.

## Cómo verificarlo en Access (Windows)

Herramientas de base de datos → Relaciones: deben aparecer las
6 tablas unidas por las 6 líneas de arriba, cada una con el
símbolo `1` del lado padre y `∞` del lado hija. Si alguna línea
falta, la relación se puede recrear a mano arrastrando la llave
primaria del padre sobre la foránea de la hija y marcando
«Exigir integridad referencial».
