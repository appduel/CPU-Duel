# CPU Duel

Comparador visual de procesadores AMD e Intel para juegos, aplicaciones, gráficos integrados y creación de contenido.

## Uso

Descarga el repositorio como ZIP, extrae todos los archivos y abre `index.html`. Las imágenes están en `assets/`; conserva esa carpeta junto al HTML. Para desarrollo, sirve esta carpeta con cualquier servidor estático. No requiere claves API, instalación ni inicio de sesión.

Selecciona marca, serie y modelo para ambos procesadores. La app incluye español, portugués e inglés, ranking de rendimiento, perfil de seis pruebas, videos y mediciones individuales. Un porcentaje solo se calcula cuando existe evidencia comparable del mismo ensayo.

## Precios por país

Moneda local y US$ aproximados aparecen juntos, con enlace directo, fecha y condición de pago. Los modelos sin oferta conservan su ficha y benchmarks; no toman precios de otra variante o país. Los productos agotados no se muestran como ofertas disponibles. No se incluyen envío ni precios de kits, PC completas, cuotas individuales o importes sin impuestos.

Consulta de precios: **2 de diciembre de 2026**. No todos los procesadores tienen oferta en todos los mercados.

| País | Moneda | Ofertas utilizables | Modelos con precio |
|---|---|---:|---:|
| Perú | PEN | 36 | 31 |
| México | MXN | 30 | 29 |
| Argentina | ARS | 76 | 63 |
| Brasil | BRL | 9 | 9 |
| Chile | CLP | 6 | 5 |

Tiendas incluidas: Cris Hardware Store, EpicTech, Cyberpuerta, Compra Gamer, Venex, KaBuM!, TerabyteShop, SP Digital y Winpy. Las fichas consultadas mediante un índice pueden reflejar un rastreo anterior a la fecha de consulta. Los precios pueden cambiar después de la consulta; la disponibilidad publicada no garantiza stock al pagar. Compra Gamer usa su catálogo público (`precioEspecial`, producto vendible con stock); se excluyen combos y precios sin impuestos.

El equivalente en dólares usa ExchangeRate-API, tasa del 2 de diciembre de 2026: unidades de moneda local por 1 USD. Se calcula `precio local / tasa`. Es referencial y no equivale al tipo de cambio de una tarjeta, tienda o modalidad cambiaria argentina. Fuente y fecha se muestran en la app.

## Placas AMD

Se ofrecen dos chipsets según socket y uso: por ejemplo B650/B850 para una configuración AM5 equilibrada, B850/X870E en gamas de alta expansión, y B550/X570 en AM4. En presupuesto hay opciones A520/B550 o A620/B850. Verifica siempre el modelo de placa, BIOS, VRM y lista de CPU compatibles. El chipset no garantiza más FPS.

## Datos y mantenimiento

- `index.html`: aplicación estática con una copia de los datos para uso offline.
- `data/cpus.json`: catálogo, pruebas y fuentes. Conserva 126 CPU y 502 registros de pruebas.
- `data/prices.json`: ofertas por modelo/país y tipos de cambio.
- `assets/prices.js` y `assets/prices.css`: lógica y estilos de precios/recomendaciones.
- `scripts/build.py`: sincroniza los datos y módulos dentro del HTML y prepara `dist/`.
- `scripts/validate.py`: verifica modelos, monedas, importes, URLs, integridad y sincronización.
- `tests/prices.cjs`: pruebas de conversiones, aislamiento por país/modelo y recomendaciones.

Después de cambiar los datos o el módulo de precios, ejecuta:

```sh
python scripts/build.py
python scripts/validate.py
node tests/prices.cjs
```

En un servidor estático, la app intenta cargar `data/prices.json`; si falla, usa la copia integrada. No promete actualización automática de las tiendas. Para publicar una actualización, verifica las fichas, conserva la evidencia y fecha, actualiza el feed y vuelve a ejecutar la construcción.

## Alcance de los resultados

Las mediciones de juegos, aplicaciones, consumo y las puntuaciones sintéticas se identifican por separado. Se conserva el resultado del modelo exacto; no se copian variantes G/GE/GT/F/K/KF. Las ventajas AMD destacadas se identifican como selección; la vista completa conserva el resto de resultados. Faltan mediciones de algunos modelos OEM y versiones poco documentadas.

Las imágenes referenciales, logotipos, publicaciones y videos conservan los derechos de sus titulares. Las fuentes originales están enlazadas dentro de la aplicación.

Autor: Cesar Luis Leo Michilerio · Cesarleo2906@gmail.com
