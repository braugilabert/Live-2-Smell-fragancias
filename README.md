# Live 2 Smell · Catálogos y prototipo web

Proyecto realizado para **Live 2 Smell**, la marca de un cliente. Incluye la adaptación de imágenes de fragancias, los catálogos editables y un prototipo web para presentar una posible ampliación comercial.

## Estructura

- `hombres/`: catálogo de hombre, imágenes finales y material de trabajo. El PowerPoint actualizado es `Live_2_Smell_difuminado_actualizado.pptx`.
- `mujeres/`: catálogo conjunto de hombre y mujer `Live2Smell_Catalogo_Completado.pptx`, imágenes en `nuevas colonias/` y el PDF de referencia `1. MUJER 2026.pdf`.
- `nichos/`: catálogo completado `Live2Smell_Catalogo_Nichos_Completado.pptx`, imágenes finales, PDF de referencia y `pendientes_nichos.txt`, con las variantes y datos que requieren revisión.
- `prototipo-web/`: prototipo navegable y archivos para preparar el catálogo de la web.
- `sitio-publicacion/`: copia de la web preparada para publicación.
- `Live-2-Smell-respaldos-git/`: respaldos de trabajo del repositorio.

Las imágenes de mujer están numeradas del 01 al 156. INTOCABLE (155) es una fragancia exclusiva; sus notas olfativas están pendientes de confirmar. Las imágenes representan los perfumes de inspiración y sus colores y formas pueden ser aproximados.

## Ver la web

Abre `prototipo-web/dist/index.html` en un navegador. La web distingue las colecciones de **mujer**, **hombre** y **nicho**, permite buscar por nombre o referencia y filtrar por gama. Cada fragancia muestra su ficha y la información olfativa disponible. El catálogo incluye 94 fichas de hombre, 156 de mujer y 57 de nicho. El comparador permite elegir dos fragancias de cualquier colección y consultar sus notas una junto a la otra.

Es una demostración: no incluye carrito, pagos, pedidos ni disponibilidad confirmada. Antes de publicarla o utilizarla comercialmente, el cliente debe revisar la información y los permisos de uso de marcas e imágenes.

## Actualizar el catálogo web

El script `prototipo-web/generar_catalogo_completo.py` utiliza `catalogo-hombres.json` para los datos de hombre y extrae las fichas de mujer y nicho de sus PowerPoints terminados. Prepara las imágenes web a partir de las carpetas `mujeres/nuevas colonias/` y `nichos/nuevas colonias/`. Necesita Python y Pillow:

```bash
python prototipo-web/generar_catalogo_completo.py
```

La web final se encuentra en `prototipo-web/dist/`. La copia `sitio-publicacion/dist/` debe actualizarse cuando se preparen cambios para publicación. Los demás scripts conservados son herramientas de elaboración y algunas versiones antiguas dependen de archivos intermedios que ya no están.
