"""La canasta de 24 productos de PROFECO, mapeada al dataset QQP.

La canasta es la de la presentación oficial de PROFECO «Quién es
Quién en los Precios, Productos de Primera Necesidad» (9 mar 2026,
precios del 23 al 27 de feb 2026): 24 productos con sus cantidades
para un hogar de 4 integrantes, tomada de la canasta alimentaria
del entonces CONEVAL. La presentación misma advierte que se usan
«productos específicos en marca y gramaje» y que, si un producto
no existe en la región, se toma un sustituto similar.

El dataset QQP no trae una columna «canasta»: trae ``producto``
(nombre genérico, p. ej. «Aceite») y ``presentacion» (el gramaje
y la variante, p. ej. «Botella 946 Ml. Canola»). El mapeo de abajo
fija, para cada producto de la canasta, las presentaciones
aceptadas del dataset, cada una con su tamaño en la unidad común
del producto. Sin esa conversión no se puede comparar nada: una
botella de 850 ml no cuesta lo mismo que una de 1 L porque sea
más barata, sino porque trae menos aceite. Es la misma idea que
pasar todo a unidades del SI antes de comparar magnitudes: el
precio que se compara es el precio POR UNIDAD (por litro, por
kilo, por gramo, por pieza, por rollo), y el costo de la canasta
es precio por unidad por cantidad de la canasta.

Reglas del mapeo, producto por producto (cada ``nota`` lo dice):
las presentaciones aceptadas son las del mismo producto en el
sentido físico — mismo bien, distinto envase o variedad cercana —;
quedan fuera los bienes distintos aunque compartan el nombre
genérico (azúcar mascabado no es azúcar estándar, chile en lata
no es chile fresco, menudo no es milanesa). Donde la presentación
exacta de la canasta no existe en octubre de 2026, se toma el
sustituto más cercano y se documenta en la nota; no se inventa
ningún precio ni se cambia ningún gramaje.

La lista de presentaciones se generó a partir del inventario real
de octubre de 2026 (290 presentaciones aceptadas); si PROFECO
agrega presentaciones en otro mes, hay que revisar el mapeo.
"""

from __future__ import annotations

# Cada entrada: nombre en la canasta, producto QQP, unidad común,
# cantidad que lleva la canasta en esa unidad, nota de criterio y
# presentaciones aceptadas como (presentacion_qqp, tamano_en_unidad).
CANASTA = [

    {
        "nombre": 'Aceite vegetal comestible',
        "producto_qqp": 'Aceite',
        "unidad": 'L',
        "cantidad": 0.946,
        "nota": 'Todas las botellas (vegetal, canola, soya, maíz, cártamo). El precio se normaliza por litro; la canasta lleva 0.946 L.',
        "presentaciones": [
            ('Botella 1 Lt. Canola', 1.0),
            ('Botella 1 Lt. Vegetal', 1.0),
            ('Botella 500 Ml. Vegetal', 0.5),
            ('Botella 750 Ml. Canola', 0.75),
            ('Botella 765 Ml. Maíz', 0.765),
            ('Botella 800 Ml. Vegetal', 0.8),
            ('Botella 825 Ml. Cártamo', 0.825),
            ('Botella 840 Ml. Canola', 0.84),
            ('Botella 840 Ml. Soya', 0.84),
            ('Botella 845 Ml. Canola', 0.845),
            ('Botella 850 Ml. Soya', 0.85),
            ('Botella 850 Ml. Vegetal', 0.85),
            ('Botella 850 Ml. Vegetal. Sabor Mantequilla', 0.85),
            ('Botella 900 Ml. Maíz', 0.9),
            ('Botella 900 Ml. Vegetal', 0.9),
            ('Botella 946 Ml. Canola', 0.946),
            ('Botella 946 Ml. Soya', 0.946),
            ('Botella 946 Ml. Vegetal', 0.946),
        ],
    },
    {
        "nombre": 'Arroz en grano',
        "producto_qqp": 'Arroz',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Todas las bolsas y el granel (750 g a 1 kg). Precio por kilo; la canasta lleva 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Chico Quebrado', 1.0),
            ('1 Kg. Granel. Grande Entero', 1.0),
            ('1 Kg. Granel. Super Extra. Grano Largo', 1.0),
            ('Bolsa 1 Kg.', 1.0),
            ('Bolsa 1 Kg. Super Extra', 1.0),
            ('Bolsa 1 Kg. Super Extra. Grano Largo', 1.0),
            ('Bolsa 1 Kg. Super Extra. Integral', 1.0),
            ('Bolsa 1 Kg. al 5%', 1.0),
            ('Bolsa 750 Gr. Integral', 0.75),
            ('Bolsa 900 Gr.', 0.9),
            ('Bolsa 900 Gr. Extra', 0.9),
            ('Bolsa 900 Gr. Extra. Grano Largo', 0.9),
            ('Bolsa 900 Gr. Grano Extra Largo', 0.9),
            ('Bolsa 900 Gr. Super Extra', 0.9),
            ('Bolsa 900 Gr. Super Extra. Grano Grueso', 0.9),
            ('Bolsa 900 Gr. Super Extra. Grano Largo', 0.9),
            ('Bolsa 900 Gr. Super Extra. Verde', 0.9),
            ('Bolsa 907 Gr. Extra', 0.907),
            ('Bolsa 907 Gr. Extra. Grano Largo', 0.907),
            ('Bolsa 907 Gr. Super Extra', 0.907),
            ('Bolsa 907 Gr. Super Extra. Grano Grueso', 0.907),
            ('Caja 750 Gr. Super Extra', 0.75),
        ],
    },
    {
        "nombre": 'Atún en hojuela',
        "producto_qqp": 'Atún',
        "unidad": 'g',
        "cantidad": 280.0,
        "nota": 'Latas y bolsas en hojuelas, trozos o desmenuzado. Se excluyen las de 30% y 20% de soya: la canasta exige máximo 5% de soya. También se excluye el atún fresco de 1 kg (otro producto). Precio por gramo; la canasta lleva 280 g (2 latas de 140 g).',
        "presentaciones": [
            ('Bolsa 110 Gr. Ensalada', 110.0),
            ('Bolsa 74 Gr. Aleta Amarilla en Trozos en Agua', 74.0),
            ('Bolsa 78 Gr. Aleta Amarilla en Trozos en Aceite con Agua', 78.0),
            ('Bolsa 78 Gr. Aleta Amarilla. en Trozos en Agua', 78.0),
            ('Lata 120 Gr. Aleta Amarilla en Hojuelas en Agua. Libre de Soya', 120.0),
            ('Lata 130 Gr. (clásico). en Hojuelas en Agua', 130.0),
            ('Lata 130 Gr. (clásico). en Hojuelas en Agua con Aceite', 130.0),
            ('Lata 130 Gr. Aleta Amarilla en Hojuelas en Agua', 130.0),
            ('Lata 130 Gr. Aleta Amarilla en Hojuelas en Agua con Aceite', 130.0),
            ('Lata 130 Gr. en Agua', 130.0),
            ('Lata 130 Gr. en Agua con Aceite. Sin Soya', 130.0),
            ('Lata 130 Gr. en Agua. Sin Soya', 130.0),
            ('Lata 130 Gr. en Desmenuzado en Agua', 130.0),
            ('Lata 130 Gr. en Hojuelas en Agua', 130.0),
            ('Lata 130 Gr. en Hojuelas en Agua con Aceite', 130.0),
            ('Lata 133 Gr. Aleta Amarilla en Hojuelas en Agua', 133.0),
            ('Lata 135 Gr. Aleta Amarilla con 4% de Soya en Aceite con Agua', 135.0),
            ('Lata 140 Gr. (clásico). Aleta Amarilla en Hojuelas en Agua', 140.0),
            ('Lata 140 Gr. (clásico). Aleta Amarilla en Hojuelas en Agua con Aceite', 140.0),
            ('Lata 140 Gr. Aleta Amarilla en Agua', 140.0),
            ('Lata 140 Gr. Aleta Amarilla en Hojuelas en Agua', 140.0),
            ('Lata 140 Gr. Aleta Amarilla en Hojuelas en Agua con Aceite', 140.0),
            ('Lata 140 Gr. Desmenuzado en Aceite. Standard. Sin Soya', 140.0),
            ('Lata 140 Gr. Desmenuzado en Agua', 140.0),
            ('Lata 140 Gr. Desmenuzado en Agua con Aceite', 140.0),
            ('Lata 140 Gr. Desmenuzado en Agua. Standard. Sin Soya', 140.0),
            ('Lata 140 Gr. en Agua', 140.0),
            ('Lata 140 Gr. en Hojuelas en Agua', 140.0),
            ('Lata 140 Gr. en Hojuelas en Agua con Aceite', 140.0),
        ],
    },
    {
        "nombre": 'Azúcar estándar',
        "producto_qqp": 'Azúcar',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Solo azúcar estándar (se excluyen mascabado y refinada: son otro producto). Precio por kilo; la canasta lleva 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Estándar Morena', 1.0),
            ('Bolsa Plástico 1 Kg. Estándar', 1.0),
            ('Bolsa Plástico 1 Kg. Estándar Morena', 1.0),
            ('Bolsa Plástico 1 Kg. Estándar o Morena', 1.0),
            ('Bolsa Plástico 1.8 Kg. Estándar', 1.8),
            ('Bolsa Plástico 1800 Gr. Estándar o Morena', 1.8),
            ('Bolsa Plástico 2 Kg. Estándar', 2.0),
            ('Bolsa Plástico 2 Kg. Estándar Morena', 2.0),
            ('Bolsa Plástico 2 Kg. Estándar o Morena', 2.0),
            ('Bolsa Plástico 900 Gr. Estándar', 0.9),
            ('Bolsa Plástico 900 Gr. Estándar o Morena', 0.9),
            ('Bolsa Plástico 907 Gr. Estándar', 0.907),
        ],
    },
    {
        "nombre": 'Carne de res',
        "producto_qqp": 'Carne Res',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Solo milanesa, el corte de referencia. Los cortes tienen precios muy distintos (menudo, falda, filete) y mezclarlos sería comparar cosas distintas; la canasta no especifica corte. 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Milanesa o de Corte Delgado o de Pulpa Blanca', 1.0),
        ],
    },
    {
        "nombre": 'Cebolla blanca',
        "producto_qqp": 'Cebolla',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Solo cebolla blanca (se excluyen morada, amarilla y cambray). 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Blanca Sin Rabo', 1.0),
            ('1 Kg. Granel. Blanca Sin Rabo. en Malla', 1.0),
            ('1 Kg. Granel. Blanca con Cáscara', 1.0),
            ('1 Kg. Granel. Blanca. Primera', 1.0),
        ],
    },
    {
        "nombre": 'Chile jalapeño',
        "producto_qqp": 'Chiles',
        "unidad": 'lata',
        "cantidad": 1.0,
        "nota": 'La canasta pide jalapeño fresco (1 kg), pero en octubre de 2026 el QQP solo monitorea chiles en lata. Se usa la lata de 220 g de rajas como sustituto, como permite la propia presentación de PROFECO. La canasta lleva 1 lata.',
        "presentaciones": [
            ('Lata 220 Gr. Jalapeños Rajas', 1.0),
        ],
    },
    {
        "nombre": 'Carne de cerdo',
        "producto_qqp": 'Carne Cerdo',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Solo chuleta, el corte de referencia, por la misma razón que la res. 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Chuleta o Chuleta Natural o Fresca/chuleta de Puerco Entrecortada o Lomo Deshuesado de Puerco o Chuleta Natural Lomo de Puerco', 1.0),
        ],
    },
    {
        "nombre": 'Frijol negro',
        "producto_qqp": 'Frijol',
        "unidad": 'kg',
        "cantidad": 0.9,
        "nota": 'Todas las variedades (negro, pinto, flor de mayo, peruano, bayo) en bolsa o granel. Precio por kilo; la canasta lleva 0.9 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Bayo', 1.0),
            ('1 Kg. Granel. Flor de Mayo', 1.0),
            ('1 Kg. Granel. Mayo Coba/peruano', 1.0),
            ('1 Kg. Granel. Negro', 1.0),
            ('1 Kg. Granel. Negro. Querétaro', 1.0),
            ('1 Kg. Granel. Peruano', 1.0),
            ('1 Kg. Granel. Pinto', 1.0),
            ('1 Kg. Granel. Pinto. Saltillo', 1.0),
            ('900 Gr. Granel. Negro', 0.9),
            ('Bolsa 1 Kg. Flor de Mayo', 1.0),
            ('Bolsa 1 Kg. Negro', 1.0),
            ('Bolsa 1 Kg. Negro. Jamapa', 1.0),
            ('Bolsa 1 Kg. Negro. San Luis', 1.0),
            ('Bolsa 1 Kg. Pinto', 1.0),
            ('Bolsa 750 Gr. Flor de Mayo', 0.75),
            ('Bolsa 900 Gr. Bayo', 0.9),
            ('Bolsa 900 Gr. Flor de Mayo', 0.9),
            ('Bolsa 900 Gr. Negro', 0.9),
            ('Bolsa 900 Gr. Negro. Jamapa', 0.9),
            ('Bolsa 900 Gr. Negro. Querétaro', 0.9),
            ('Bolsa 900 Gr. Peruano', 0.9),
            ('Bolsa 900 Gr. Pinto', 0.9),
            ('Bolsa 900 Gr. Pinto (nacional)', 0.9),
            ('Bolsa 906 Gr. Negro', 0.906),
            ('Bolsa 906 Gr. Pinto', 0.906),
            ('Bolsa 907 Gr. Negro', 0.907),
            ('Bolsa 907 Gr. Negro. Querétaro', 0.907),
            ('Bolsa 907 Gr. Pinto', 0.907),
            ('Bolsa 908 Gr. Negro', 0.908),
            ('Bolsa 908 Gr. Pinto', 0.908),
        ],
    },
    {
        "nombre": 'Huevo de gallina',
        "producto_qqp": 'Huevo',
        "unidad": 'pieza',
        "cantidad": 18.0,
        "nota": 'Paquetes y carteras de 12, 18 y 30 piezas, blanco y rojo. Se excluye el huevo a granel por kilo: sin el peso por pieza no se puede pasar a precio por pieza. Precio por pieza; la canasta lleva 18.',
        "presentaciones": [
            ('Cartera C/30 Blanco', 30.0),
            ('Paquete C/12 Blanco', 12.0),
            ('Paquete C/12 Rojo', 12.0),
            ('Paquete C/18 Blanco', 18.0),
            ('Paquete C/18 Blanco. Jumbo', 18.0),
            ('Paquete C/18 Blanco. Mediano', 18.0),
            ('Paquete C/18 Rojo', 18.0),
            ('Paquete C/30 Blanco', 30.0),
        ],
    },
    {
        "nombre": 'Jabón de tocador',
        "producto_qqp": 'Jabón de Tocador',
        "unidad": 'pieza',
        "cantidad": 1.0,
        "nota": 'Todas las barras (120 a 200 g). La canasta cuenta piezas, no gramos: una barra es una pieza. 1 pieza.',
        "presentaciones": [
            ('Barra 120 Gr. Dermolimpiador', 1.0),
            ('Barra 120 Gr. Sensación Humectante. Oliva y Aloe', 1.0),
            ('Barra 135 Gr.', 1.0),
            ('Barra 135 Gr. Aloe Vera', 1.0),
            ('Barra 135 Gr. Antibacterial. (rosa)', 1.0),
            ('Barra 135 Gr. Aqua', 1.0),
            ('Barra 135 Gr. Coco', 1.0),
            ('Barra 135 Gr. Menta & Hierbabuena', 1.0),
            ('Barra 135 Gr. Neutro', 1.0),
            ('Barra 150 Gr.', 1.0),
            ('Barra 150 Gr. (rosa)', 1.0),
            ('Barra 150 Gr. Amarillo', 1.0),
            ('Barra 150 Gr. Antibacterial', 1.0),
            ('Barra 150 Gr. Antibacterial. (rosa)', 1.0),
            ('Barra 150 Gr. Antibacterial. Protección Neutra', 1.0),
            ('Barra 150 Gr. Avena', 1.0),
            ('Barra 150 Gr. Blanco', 1.0),
            ('Barra 150 Gr. Brisa Radiante', 1.0),
            ('Barra 150 Gr. Equilibrio Neutro', 1.0),
            ('Barra 150 Gr. Hidratación Natural', 1.0),
            ('Barra 150 Gr. Rosa', 1.0),
            ('Barra 150 Gr. Siente la Frescura', 1.0),
            ('Barra 150 Gr. Verde', 1.0),
            ('Barra 160 Gr. Antibacterial. (rosa)', 1.0),
            ('Barra 175 Gr.', 1.0),
            ('Barra 200 Gr. Neutro', 1.0),
            ('Caja C/barra 200 Gr. Neutro', 1.0),
            ('Caja con Barra 135 Gr. Original', 1.0),
        ],
    },
    {
        "nombre": 'Jitomate saladet',
        "producto_qqp": 'Jitomate',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Solo saladet (se excluye el bola y el tomatito salsero). 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Saladette/huaje o Tomate Saladette/huaje', 1.0),
            ('1 Kg. Granel. Saladette/huaje o Tomate Saladette/huaje. Primera', 1.0),
            ('1 Kg. Granel. Saladette/huaje o Tomate Saladette/huaje. Segunda', 1.0),
            ('1 Kg. en Malla. Saladette/huaje o Tomate Saladette/huaje', 1.0),
        ],
    },
    {
        "nombre": 'Leche de vaca',
        "producto_qqp": 'Leche Ultrapasteurizada',
        "unidad": 'L',
        "cantidad": 5.0,
        "nota": 'Todas las cajas y bolsas de 1 L (entera, light, descremadas) y la caja de 200 ml descremada. Se excluye la leche chocolatada. Precio por litro; la canasta lleva 5 L.',
        "presentaciones": [
            ('Bolsa 1 Lt. Entera', 1.0),
            ('Caja 1 Lt. Entera', 1.0),
            ('Caja 1 Lt. Light', 1.0),
            ('Caja 1 Lt. Light. Deslactosada', 1.0),
            ('Caja 1 Lt. Parcialmente Descremada. Azul', 1.0),
            ('Caja 1 Lt. Parcialmente Descremada. Light', 1.0),
            ('Caja 1 Lt. Parcialmente Descremada. Light. Baja en Grasa', 1.0),
            ('Caja 1 Lt. Parcialmente Descremada. Semi', 1.0),
            ('Caja 1 Lt. Semidescremada', 1.0),
            ('Caja 1 Lt. Semidescremada. Reducida en Grasa', 1.0),
            ('Caja 200 Ml. Parcialmente Descremada', 0.2),
            ('Envase o Caja 1 Lt. Entera', 1.0),
        ],
    },
    {
        "nombre": 'Limón',
        "producto_qqp": 'Limón',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Persa y colima, a granel o en malla, de 1 kg (y una malla de 1.5 kg). Se excluye el limón real amarillo. 1 kg.',
        "presentaciones": [
            ('1 Kg. Agrio con Semilla', 1.0),
            ('1 Kg. Agrio con Semilla o Colima', 1.0),
            ('1 Kg. Agrio con Semilla o Colima. Upc 4306. en Malla', 1.0),
            ('1 Kg. Agrio con Semilla o Colima. en Malla', 1.0),
            ('1 Kg. Granel. Agrio Sin Semilla o Persa', 1.0),
            ('1 Kg. Granel. Agrio Sin Semilla. en Malla', 1.0),
            ('1 Kg. Granel. Agrio con Semilla o Colima', 1.0),
            ('1 Kg. Granel. Mexicano con Semilla', 1.0),
            ('1 Kg. Granel. Persa. Primera', 1.0),
            ('1.5 Kg. Agrio con Semilla o Colima. en Malla', 1.5),
        ],
    },
    {
        "nombre": 'Manzana',
        "producto_qqp": 'Manzana',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Todas las variedades (red delicious, granny smith, royal gala, golden, roja) de 1 kg, y las bolsas de 1.36 kg. 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Gala. en Bolsa', 1.0),
            ('1 Kg. Granel. Golden', 1.0),
            ('1 Kg. Granel. Golden Delicious', 1.0),
            ('1 Kg. Granel. Golden. Escolar', 1.0),
            ('1 Kg. Granel. Golden. Mediana', 1.0),
            ('1 Kg. Granel. Golden. Primera', 1.0),
            ('1 Kg. Granel. Granny Smith', 1.0),
            ('1 Kg. Granel. Red Delicious. Primera', 1.0),
            ('1 Kg. Granel. Red Delicious/roja/roja Mediana/roja Americana', 1.0),
            ('1 Kg. Granel. Roja', 1.0),
            ('1 Kg. Granel. Roja Chihuahua', 1.0),
            ('1 Kg. Granel. Roja Delicia', 1.0),
            ('1 Kg. Granel. Roja de Importación', 1.0),
            ('1 Kg. Granel. Roja. en Bolsa', 1.0),
            ('1 Kg. Granel. Roja. en Malla', 1.0),
            ('1 Kg. Granel. Rome Beauty', 1.0),
            ('1 Kg. Granel. Royal Gala', 1.0),
            ('1 Kg. Red Delicious', 1.0),
            ('1.36 Kg. Golden. en Bolsa', 1.36),
            ('1.36 Kg. Red Delicious. en Bolsa', 1.36),
        ],
    },
    {
        "nombre": 'Plátano',
        "producto_qqp": 'Plátano',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Solo plátano Tabasco (se excluye el macho, que es otro producto). 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Tabasco. Primera', 1.0),
            ('1 Kg. Granel. Tabasco/chiapas/roatán/portalimón', 1.0),
            ('1 Kg. Penca. Tabasco/chiapas/roatán/portalimón', 1.0),
        ],
    },
    {
        "nombre": 'Pan blanco de caja',
        "producto_qqp": 'Pan de Caja',
        "unidad": 'g',
        "cantidad": 680.0,
        "nota": 'Todos los paquetes (210 a 680 g), blanco e integral, tostado o de barra. Precio por gramo; la canasta lleva 680 g.',
        "presentaciones": [
            ('Paquete 210 Gr. Tostado. Clásico', 210.0),
            ('Paquete 567 Gr. Rebanado Blanco', 567.0),
            ('Paquete 612 Gr. Rebanado Natural', 612.0),
            ('Paquete 680 Gr. Blanco', 680.0),
            ('Paquete 680 Gr. Blanco. Pan de Barra', 680.0),
            ('Paquete 680 Gr. Rebanado. Blanco', 680.0),
            ('Paquete 680.37 Gr. Blanco', 680.37),
            ('Paquete Chico 350 Gr. Rebanado Blanco', 350.0),
            ('Paquete Chico 350 Gr. Rebanado Integral', 350.0),
            ('Paquete Grande 620 Gr. Rebanado Blanco', 620.0),
            ('Paquete Grande 620 Gr. Rebanado Blanco. Rinde', 620.0),
            ('Paquete Grande 620 Gr. Rebanado Integral', 620.0),
            ('Paquete Grande 624 Gr. Rebanado Blanco', 624.0),
            ('Paquete Grande 625 Gr. Rebanado Blanco', 625.0),
            ('Paquete Grande 640 Gr. Rebanado Blanco', 640.0),
            ('Paquete Grande 680 Gr. Rebanado Integral. con Masa Madre', 680.0),
            ('Paquete Mediano 454 Gr. Rebanado Blanco', 454.0),
        ],
    },
    {
        "nombre": 'Papa blanca',
        "producto_qqp": 'Papa',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Solo papa alfa/blanca (se excluyen russet y morena americana). 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Alfa/blanca', 1.0),
            ('1 Kg. Granel. Alfa/blanca. Primera', 1.0),
            ('1 Kg. Granel. Alfa/blanca. en Malla', 1.0),
        ],
    },
    {
        "nombre": 'Papel higiénico',
        "producto_qqp": 'Papel Higiénico',
        "unidad": 'rollo',
        "cantidad": 4.0,
        "nota": 'Todos los paquetes (4 a 32 rollos). La canasta cuenta rollos, no hojas: el precio se normaliza por rollo. La canasta lleva 4 rollos.',
        "presentaciones": [
            ('Paquete 12 Rollos. 200 Hojas Dobles', 12.0),
            ('Paquete 12 Rollos. 320 Hojas Dobles', 12.0),
            ('Paquete 16 Rollos. 200 Hojas Dobles', 16.0),
            ('Paquete 18 Rollos. Hoja Doble', 18.0),
            ('Paquete 24 Rollos. 200 Hojas Dobles', 24.0),
            ('Paquete 24 Rollos. 300 Hojas Dobles', 24.0),
            ('Paquete 32 Rollos. 200 Hojas Dobles', 32.0),
            ('Paquete 32 Rollos. 247 Hojas Dobles', 32.0),
            ('Paquete 4 Rollos 160 Hojas Dobles', 4.0),
            ('Paquete 4 Rollos. 180 Hojas Triples', 4.0),
            ('Paquete 4 Rollos. 185 Hojas Dobles', 4.0),
            ('Paquete 4 Rollos. 195 Hojas Dobles', 4.0),
            ('Paquete 4 Rollos. 200 Hojas', 4.0),
            ('Paquete 4 Rollos. 200 Hojas Dobles', 4.0),
            ('Paquete 4 Rollos. 250 Hojas Dobles', 4.0),
            ('Paquete 4 Rollos. 280 Hojas Dobles. Lavanda', 4.0),
            ('Paquete 4 Rollos. 285 Hojas Dobles', 4.0),
            ('Paquete 4 Rollos. 300 Hojas Dobles', 4.0),
            ('Paquete 4 Rollos. 300 Hojas Dobles. Regular', 4.0),
            ('Paquete 4 Rollos. 341 Hojas Dobles', 4.0),
            ('Paquete 4 Rollos. 400 Hojas Dobles', 4.0),
            ('Paquete 4 Rollos. Xxl Hojas Dobles', 4.0),
            ('Paquete 8 Rollos. 280 Hojas Dobles', 8.0),
        ],
    },
    {
        "nombre": 'Pasta para sopa',
        "producto_qqp": 'Pasta para Sopa',
        "unidad": 'g',
        "cantidad": 220.0,
        "nota": 'Todos los paquetes (180 a 220 g) y el granel de 1 kg. Precio por gramo; la canasta lleva 220 g.',
        "presentaciones": [
            ('1 Kg. Granel. Incluye Pasta Larga', 1000.0),
            ('Bolsa 200 Gr. Fideo Cortado', 200.0),
            ('Bolsa 200 Gr. Spaghetti', 200.0),
            ('Paquete 180 Gr. Spaghetti', 180.0),
            ('Paquete 200 Gr. Codo', 200.0),
            ('Paquete 200 Gr. Codo 2', 200.0),
            ('Paquete 200 Gr. Codo Mediano', 200.0),
            ('Paquete 200 Gr. Espaguetti', 200.0),
            ('Paquete 200 Gr. Estrella', 200.0),
            ('Paquete 200 Gr. Fideo', 200.0),
            ('Paquete 200 Gr. Fideo 0', 200.0),
            ('Paquete 200 Gr. Fideo 1', 200.0),
            ('Paquete 200 Gr. Fideo 2', 200.0),
            ('Paquete 200 Gr. Fideo Cortado No. 1', 200.0),
            ('Paquete 200 Gr. Fideo Mediano', 200.0),
            ('Paquete 200 Gr. Fideo No. 2', 200.0),
            ('Paquete 200 Gr. Lengua', 200.0),
            ('Paquete 200 Gr. Lengüita', 200.0),
            ('Paquete 200 Gr. Letra', 200.0),
            ('Paquete 200 Gr. Letras', 200.0),
            ('Paquete 200 Gr. Munición', 200.0),
            ('Paquete 200 Gr. Pluma', 200.0),
            ('Paquete 200 Gr. Spaghetti', 200.0),
            ('Paquete 200 Gr. Spaghetti No. 5', 200.0),
            ('Paquete 220 Gr. Fideo 2', 220.0),
            ('Paquete 220 Gr. Fideo Mediano', 220.0),
            ('Paquete 220 Gr. Moñito', 220.0),
            ('Paquete 220 Gr. Spaghetti', 220.0),
        ],
    },
    {
        "nombre": 'Carne de pollo',
        "producto_qqp": 'Carne Pollo',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Solo pollo entero (se excluyen pierna, pechuga y muslo: otros precios). 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel. Entero', 1.0),
            ('1 Kg. Granel. Entero. con Vísceras o Tipo Super o Entero Supermercado o Canal Entera', 1.0),
            ('1 Kg. Granel. Entero. con Vísceras. Amarillo. Fresco', 1.0),
        ],
    },
    {
        "nombre": 'Sardina en tomate',
        "producto_qqp": 'Sardina',
        "unidad": 'lata',
        "cantidad": 1.0,
        "nota": 'Lata de 425 g en tomate. 1 lata.',
        "presentaciones": [
            ('Lata 425 Gr. en Tomate', 1.0),
        ],
    },
    {
        "nombre": 'Tortilla de maíz',
        "producto_qqp": 'Tortilla de Maíz',
        "unidad": 'kg',
        "cantidad": 4.0,
        "nota": 'Todas las de 1 kg, a granel o en bolsa, blanca o amarilla. Precio por kilo; la canasta lleva 4 kg.',
        "presentaciones": [
            ('1 Kg. Granel', 1.0),
            ('1 Kg. Granel. Amarilla', 1.0),
            ('1 Kg. Granel. Amarilla. Chica', 1.0),
            ('1 Kg. Granel. Blanca. Chica', 1.0),
            ('Bolsa 1 Kg.', 1.0),
            ('Bolsa 1 Kg. Amarilla', 1.0),
            ('Bolsa 1 Kg. Blanca', 1.0),
        ],
    },
    {
        "nombre": 'Zanahoria',
        "producto_qqp": 'Zanahoria',
        "unidad": 'kg',
        "cantidad": 1.0,
        "nota": 'Todas las de 1 kg (mediana, grande, primera, en malla). 1 kg.',
        "presentaciones": [
            ('1 Kg. Granel', 1.0),
            ('1 Kg. Granel. Grande', 1.0),
            ('1 Kg. Granel. Mediana', 1.0),
            ('1 Kg. Granel. Primera', 1.0),
            ('1 Kg. en Malla', 1.0),
        ],
    },
]

# Las dos semanas completas (lun-vie) más recientes del archivo de
# octubre de 2026. La semana 1 sirve para la variación semanal.
SEMANAS = [
    {"semana": "2026-10-19", "inicio": "2026/10/19", "fin": "2026/10/23",
     "etiqueta": "19 al 23 de octubre de 2026"},
    {"semana": "2026-10-26", "inicio": "2026/10/26", "fin": "2026/10/30",
     "etiqueta": "26 al 30 de octubre de 2026"},
]

# Archivos del RAR de 2026 que se usan (mes de octubre, el más
# reciente del archivo descargado el 5 dic 2026).
ARCHIVOS_OCTUBRE = [
    "data/extracted/2026/10-2026_Q1.csv",
    "data/extracted/2026/10-2026_Q2.csv",
]

# Columnas del CSV que lee la ingesta (las demás se ignoran).
COLUMNAS_CSV = [
    "producto", "presentacion", "marca", "categoria", "catalogo",
    "precio", "fecha_registro", "cadena_comercial", "giro",
    "nombre_comercial", "direccion", "estado", "municipio",
    "latitud", "longitud",
]


def mapa_presentaciones():
    """(producto_qqp, presentacion) -> (id_producto, id_presentacion, tamano)."""
    mapa = {}
    id_pres = 0
    for id_prod, item in enumerate(CANASTA, start=1):
        for presentacion, tamano in item["presentaciones"]:
            id_pres += 1
            mapa[(item["producto_qqp"], presentacion)] = (
                id_prod, id_pres, tamano)
    return mapa


def semana_de(fecha):
    """La semana (lunes) a la que pertenece una fecha 'aaaa/mm/dd'."""
    for sem in SEMANAS:
        if sem["inicio"] <= fecha <= sem["fin"]:
            return sem["semana"]
    return None
