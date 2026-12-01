# FitCart — ALDI extractor MVP

Módulo de validación independiente. No modifica `scraper.py`, `ofertas.json` ni otros componentes existentes.

## Requisitos
- Python 3.10+
- PyMuPDF (`pymupdf`)

## Ejecución
```bash
pip install pymupdf
python aldi_extractor.py --pdf aldi_folleto.pdf --out diagnosticos/aldi/aldi_candidates.json
```

Por defecto analiza las páginas físicas 5, 8, 10, 12 y 43 del folleto de validación.

## Mejoras de esta iteración
- Separa fichas de producto que el PDF entrega fusionadas en un mismo bloque.
- Excluye algunos encabezados de sección que no son productos.
- Distingue candidatos de precio de venta de precios unitarios como €/kg o €/l.
- Conserva las coordenadas y marca los registros para revisión visual.
- Sigue sin asignar automáticamente un precio cuando la relación no es segura.

## Validación local realizada
- 6 pruebas unitarias superadas.
- Folleto real: 35 candidatos en las páginas 5, 8, 10, 12 y 43.
- Sin IA y sin OCR.

Los 35 registros siguen siendo candidatos, no 35 ofertas verificadas. Antes de importar a FitCart hay que comprobar visualmente la asociación producto-precio, las cantidades y las promociones.
