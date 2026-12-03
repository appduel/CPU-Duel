# CPU Duel v1.0

Comparador visual de 126 procesadores AMD e Intel para juegos, aplicaciones, gráficos integrados y creación de contenido. Español, portugués e inglés. Autor: Cesar Luis Leo Michilerio · Cesarleo2906@gmail.com.

## Usar la aplicación

Selecciona marca, serie y modelo. Elige jugar, trabajar, uso diario o creación de contenido. La araña muestra seis pruebas de CPU; los resultados de cada aplicación y juego conservan sus fuentes. Puedes guardar duelos y cambiar el país de precios.

La web y su APK se publican desde este repositorio mediante GitHub Pages y GitHub Actions. La dirección configurada se encuentra en `app-config.json`. GitHub Pages necesita estar habilitado; con GitHub Free el repositorio debe ser público. Publicar este código no actualiza automáticamente el dominio externo tecnobitok.com.

Para usarla en PC sin servidor, descarga el ZIP del repositorio y abre `index.html`, conservando `assets/` y `data/` a su lado. La web instalada guarda una copia tras la primera carga correcta mediante su service worker. La APK tiene una copia interna desde la instalación, sin necesitar una primera conexión.

## APK para Android

- Descarga instalable: `downloads/CPU-Duel.apk`. Android 10 o posterior, WebView del sistema actualizado.
- Con internet abre la web configurada. Sin conexión, ante un error HTTP o tras 10 segundos sin cargar, abre la copia interna.
- Los botones superiores permiten abrir la copia interna y reintentar la conexión manualmente.
- La copia interna contiene el catálogo, benchmarks, fuentes, precios de referencia e imágenes. YouTube, fichas de tiendas y publicaciones externas requieren internet.
- Web y copia interna conservan preferencias y duelos por separado en sus respectivos orígenes.
- La copia interna corresponde a la fecha indicada en la app. Los cambios de código y de esa copia requieren instalar una nueva APK; no se instalan actualizaciones por sí solas.
- Firma propia estable, sin permisos de cámara, ubicación, archivos ni cuentas. Solo internet y estado de conexión. No contiene claves API ni la llave privada de firma.
- `downloads/SHA256SUMS.txt` permite comprobar la integridad de la descarga.

La llave privada y su contraseña se entregan por separado al propietario. No se suben a este repositorio. Para actualizar la APK sin desinstalar, firma con esa misma llave y aumenta `versionCode` y `versionName` en el manifiesto.

## Datos y fiabilidad

La base tiene **586 pruebas, 9.521 resultados numéricos, 238 fuentes y 146 videos**. Hay juegos medidos para 76 modelos y aplicaciones de laboratorio para 73. [La cobertura completa](docs/coverage.md) identifica las seis variantes OEM sin mediciones verificadas y los 17 modelos sin video exacto localizado. Una ficha sin mediciones no hereda resultados de otra variante.

Los porcentajes requieren dos resultados del mismo ensayo. No se mezclan FPS con gráficos integrados y GPU dedicada ni datos públicos de equipos distintos con pruebas controladas. Las referencias sintéticas se identifican; no predicen los FPS. Las selecciones favorables a AMD se anuncian como selección; la vista completa conserva todas las pruebas.

Se incorporaron pruebas de Notebookcheck para Core i5-12400F y modelos sin K, con la advertencia de límites de potencia desactivados. Mogalabo aporta juegos y aplicaciones para Core Ultra 7 265F y sus rivales. Se excluyeron su juego con configuración contradictoria (DLSS sobre Radeon), los juegos con cuadros generados y el promedio mixto. Los envíos individuales de Blender Open Data muestran versión y sistema, sin calcular una ventaja entre equipos.

Los videos enlazan al canal original y a capítulos cuando están publicados. Su disponibilidad puede cambiar según canal y región; un enlace de búsqueda no se presenta como video verificado. Las imágenes de familia son referenciales. Marcas, imágenes y publicaciones conservan sus derechos originales.

## Precios

Perú (PEN), México (MXN), Argentina (ARS), Brasil (BRL) y Chile (CLP). Se muestran moneda local y US$ aproximados, tienda, pago, fecha y enlace. No incluyen envío. Se excluyen cuotas individuales, kits, PC completas y variantes de otro modelo. Las ofertas agotadas quedan fuera de las disponibles.

La conversión usa ExchangeRate-API: `precio local / unidades de moneda local por USD`. La tasa y fecha se indican. No equivale al tipo de cambio de un banco, tarjeta o modalidad cambiaria argentina. Las fichas consultadas mediante índices pueden corresponder a un rastreo anterior. Verifica siempre el precio y stock en la tienda.

El workflow **CPU Duel prices and Pages** consulta diariamente a las 00:30 UTC (19:30 en Perú), y admite ejecución manual. Lee el catálogo público de Compra Gamer y los metadatos de las fichas existentes. Cambia una oferta solo cuando identifica modelo, moneda, precio y disponibilidad sin ambigüedad. Si no puede verificarla, conserva precio y fecha anteriores y registra el motivo en `data/price-audit.json`. No supera CAPTCHA ni bloqueos. Las ofertas de más de siete días llevan una advertencia.

Al abrir la web o recuperar conexión se consulta el catálogo publicado. Si falla, usa la última copia válida guardada. La automatización no garantiza verificar todas las tiendas: algunas no exponen datos suficientes. La cobertura de precios por país está en `docs/price-coverage.json`.

## Placa y fuente

Se ofrecen dos chipsets AMD según socket y uso: por ejemplo B650/B850 o B850/X870E en AM5 y B550/X570 en AM4, con alternativas económicas. El chipset no garantiza más FPS. Confirma BIOS, soporte de CPU, VRM, conexiones y espacio del gabinete para la placa concreta.

La potencia declarada y la medida se distinguen. La fuente recomendada estima el equipo con la GPU elegida; no es una medición ni sustituye la recomendación del fabricante de la tarjeta gráfica.

## Desarrollo y comprobaciones

Sin dependencias para la web: Python 3.12 y Node 22 para construcción y pruebas.

```sh
python scripts/audit_data.py
python scripts/build.py
python scripts/validate.py
python tests/test_price_updater.py
node tests/prices.cjs
node tests/offline.cjs
node tests/performance.cjs
```

Para refrescar precios: `python scripts/update_prices.py`. No cambia los benchmarks automáticamente. Conserva toda evidencia y revisa las condiciones antes de incorporar nuevas mediciones.

Para compilar Android: JDK 21, Android Platform 35 y Build Tools 35.0.1. Ejecuta `scripts/build.py`, `scripts/prepare_android.py` y `bash android/build.sh`. La firma exige `CPU_KEYSTORE` y `CPU_KEYSTORE_PASS` en el entorno, nunca en el código. Con `CPU_UNSIGNED=1` se genera solo un artefacto de comprobación no instalable. El flujo de CI compila sin acceder a la llave. Pages distribuye la APK firmada revisada de `downloads/`.

## Validación y límites

Se comprobaron integridad de datos, porcentajes al invertir 8.925 pares, conversiones en 630 combinaciones modelo/país, dos chipsets por AMD, fallos de red/caché y compilación Android. La APK se inspecciona y su firma se verifica. Falta una prueba de instalación y funcionamiento en un teléfono físico; no se afirma que se haya realizado.

## Material de venta y AMD Performance Labs

“Cómo vender Ryzen” muestra siete documentos originales en español según los modelos seleccionados; también permite explorar todas las familias. Las páginas se incluyen en la web y en la copia interna de Android para lectura offline. El PDF original se abre desde la web pública.

Se incorporan 64 registros relativos transcritos de gráficas AMD: Ryzen 9850X3D/9800X3D frente a Core Ultra 9 285K; 7600X3D/9600X/9700X frente a Ultra 200S Plus; 9950X3D2 frente a 9950X3D. BOXX Performance Labs se identifica como laboratorio donde corresponde. Estos índices usan base 100, no son FPS ni puntuaciones brutas y no se combinan con laboratorios independientes para el ranking o los resúmenes generales. Se conservan las pérdidas de AMD publicadas, incluidas VRay y Cinebench de un hilo.

El documento cuyo archivo original menciona “7040” corresponde a Ryzen 7000 para servidores de entrada (7700X/7950X). Sus comparaciones Xeon y una cifra contradictoria de Phoronix no se incorporan al catálogo de escritorio. Las cifras de FPS/dólar de abril de 2026 tampoco sustituyen precios actuales o porcentajes de velocidad. El manifest `salesDocuments` conserva hash SHA-256 y nombre original de cada PDF.
