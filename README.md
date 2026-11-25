# Live 2 Smell · Catálogo y prototipo web

Proyecto realizado para **Live 2 Smell**, la marca de un cliente. Reúne el trabajo de creación y adaptación de imágenes de fragancias, la actualización del catálogo en PowerPoint y un prototipo de web comercial para presentar una posible ampliación futura del proyecto.

## El proyecto

El encargo partía de un catálogo editable y varias imágenes de referencia facilitadas por el cliente. El objetivo fue completar las fichas de perfumes manteniendo una estética común: el frasco y la identidad de Live 2 Smell, con variaciones en el perfume que se vierte y en el color del líquido según cada referencia.

El trabajo incluyó la preparación y revisión de imágenes con ayuda de herramientas de generación y edición, el ajuste del desenfoque de los frascos de referencia y la colocación de las imágenes en el PowerPoint. Las marcas y los perfumes citados en las fichas son referencias de inspiración incluidas en el material original del cliente.

## Entregables principales

- **`Live_2_Smell_difuminado_actualizado.pptx`**: catálogo actualizado con las imágenes revisadas.
- **`nuevas colonias/`**: 90 imágenes nuevas, numeradas y nombradas según su perfume de referencia.
- **`imagenes colonias/`**: imágenes de ejemplo facilitadas para el proyecto.
- **`versiones antes de difuminar/`**: copia de las imágenes antes de la última revisión de desenfoque.
- **`Live_2_Smell_Plantilla_37_Paginas_Editable.pptx.pptx`**: presentación original recibida.
- **`prototipo-web/`**: demostración navegable del catálogo, con sus archivos y datos.

El material contiene **94 fichas identificadas**: las cuatro imágenes iniciales de la presentación y 90 imágenes nuevas. La numeración pasa de la 059 a la 065 porque las fichas 060–064 no aparecen en el documento original. Las páginas de plantilla posteriores se conservan en el PowerPoint.

## Prototipo de catálogo web

El prototipo presenta las 94 fichas identificadas con sus imágenes, nombre, referencia de inspiración y datos olfativos disponibles en el PowerPoint. Incluye búsqueda, filtros por gama, ordenación y una ficha ampliada de cada fragancia. Se adapta a móvil, tableta y ordenador.

Para verlo localmente, abre **`prototipo-web/dist/index.html`** en un navegador. No hace falta instalar dependencias ni iniciar un servidor. La primera carga puede tardar un poco al mostrar las imágenes.

La web es una **demostración**, no una tienda operativa: no incluye precios, disponibilidad confirmada, carrito, pagos, gestión de pedidos ni contacto conectado. Antes de publicarla habría que revisar con el cliente los textos, la información de producto, los derechos y permisos de uso de las imágenes y marcas de referencia, y definir las funciones y condiciones comerciales definitivas.

### Estructura web

```text
prototipo-web/
├── generar_catalogo.py  # extrae datos del PowerPoint y prepara imágenes web
└── dist/
    ├── index.html       # página principal
    ├── styles.css       # diseño adaptable
    ├── app.js           # búsqueda, filtros y fichas
    ├── catalogo.js      # datos del catálogo
    └── img/             # imágenes optimizadas para la web
```

La web se ha construido con HTML, CSS y JavaScript. El script de preparación utiliza Python y Pillow y toma los datos de la presentación original y las imágenes finales de `nuevas colonias/`. Para una web comercial real convendría pasar el catálogo a una fuente de datos mantenible y verificar cada ficha con el cliente.

## Sobre las imágenes

Las imágenes nuevas son interpretaciones generadas y editadas a partir de las referencias disponibles. La forma o el color de los perfumes de origen pueden no ser reproducciones exactas. Los nombres, notas y referencias del prototipo proceden del PowerPoint facilitado y deben revisarse antes de su publicación.

La marca Live 2 Smell y los materiales aportados por el cliente se presentan en este proyecto para desarrollar y enseñar el trabajo encargado. La posible publicación, entrega de código, cesión de derechos y uso en un portafolio deben acordarse con el cliente.

## Estado

Catálogo visual y PowerPoint completados; prototipo web preparado para demostración y pendiente de revisión y aprobación del cliente.
