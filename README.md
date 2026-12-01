# FitCart V2 — España

V2 parte de la versión mejorada de FitCart. Mantiene la PWA (HTML/CSS/JS), recetas, cesta y scraper multi-supermercado, y añade una ruta de diagnóstico de Aldi sin IA y soporte seleccionable para Gemini o Groq.

## Cambios principales

- **Gemini como proveedor predeterminado** (`AI_PROVIDER=gemini`). Groq se conserva como alternativa (`AI_PROVIDER=groq`).
- Gemini usa `google-genai` y el modelo configurable `GEMINI_MODEL` (por defecto `gemini-2.5-flash`). Cada lote se intenta una sola vez para evitar repetir llamadas y gastar cuota en reintentos ciegos.
- **Diagnóstico Aldi sin IA**: `diagnostico_aldi.py` abre la página oficial, detecta controles/enlaces de descarga, intenta pulsar Descargar, intercepta respuestas PDF y guarda HTML, PDF (si se obtiene) e informe JSON.
- El scraper de producción intenta también el botón Descargar de Aldi antes de recurrir al texto del visor.
- Las ofertas recuperadas del histórico llevan `origenDato=historico_reutilizado`; no se reutilizan como activas cuando no se puede verificar su vigencia.
- `validar_ofertas.py` revisa IDs, precios, €/kg y fechas sin modificar el JSON ni consumir IA.
- `.env.example` y `.gitignore` para no subir claves.

## Requisitos Windows 10

Python 3.11 recomendado. En PowerShell, desde la carpeta del repositorio:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
playwright install chromium
```

Si PowerShell bloquea `Activate.ps1`, no hace falta cambiar la política global. Ejecuta en esa terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Para OCR en Windows se necesita instalar Tesseract por separado y configurar `TESSERACT_CMD` si no está en PATH. El diagnóstico Aldi no necesita Tesseract.

## 1) Diagnosticar Aldi sin gastar tokens

No necesitas configurar `GEMINI_API_KEY` ni `GROQ_API_KEY` para este paso.

```powershell
python diagnostico_aldi.py --url "https://www.aldi.es/folleto/semanal-49-2026.html?page=1" --region "Península"
```

Se crea `diagnosticos/aldi/` con:

- `diagnostico_aldi.json`: estado HTTP, enlaces/botones, respuestas PDF, número de páginas y diagnóstico.
- `aldi_page.html`: HTML renderizado guardado localmente.
- `aldi_folleto.pdf`: solo si se logra descargar/capturar.

Códigos de salida: `0` PDF descargado; `2` no se detectó PDF (el informe igualmente se guarda). No se invoca ningún modelo de IA.

Si el PDF no se descarga automáticamente, abre el HTML guardado o la web oficial y pulsa Descargar manualmente. El informe nos permitirá ajustar el selector o inspeccionar el enlace concreto sin ejecutar todo el scraper.

## 2) Configurar Gemini

Crea tu clave en Google AI Studio: https://aistudio.google.com/app/apikey

Copia `.env.example` como `.env` y completa `GEMINI_API_KEY`. Para cargarlo automáticamente, puedes ejecutar el scraper mediante PowerShell:

```powershell
$env:AI_PROVIDER="gemini"
$env:GEMINI_API_KEY="TU_CLAVE"
$env:GEMINI_MODEL="gemini-2.5-flash"
python scraper.py
```

No subas `.env` a GitHub. Añade `GEMINI_API_KEY` en GitHub → Settings → Secrets and variables → Actions para el workflow. El workflow ya espera ese secreto.

Para usar Groq manualmente: `AI_PROVIDER=groq` y `GROQ_API_KEY`.

## 3) Ejecutar el scraper completo

```powershell
$env:AI_PROVIDER="gemini"
$env:GEMINI_API_KEY="TU_CLAVE"
python scraper.py
```

## 4) Auditar las ofertas

```powershell
python validar_ofertas.py
```

El auditor no modifica `ofertas.json`. Informa de posibles discrepancias para revisión humana. No debe interpretarse cada aviso como un error confirmado: algunos productos no expresan el peso en el nombre o tienen formatos especiales.

## 5) Abrir la aplicación web local

Desde la carpeta del proyecto:

```powershell
python -m http.server 8000
```

Abre http://localhost:8000.

## Automatización

El workflow de GitHub Actions conserva la programación de la versión base. Para pruebas iniciales, ejecuta primero el diagnóstico Aldi manualmente y revisa sus artefactos antes de activar la extracción completa.

## Limitaciones conocidas / siguiente auditoría

- Aldi puede cambiar el flujo del botón de descarga o exigir una región/cookies; por eso el diagnóstico guarda HTML y metadatos de red.
- La descarga del PDF no implica que la extracción de productos sea correcta. El siguiente test será extraer texto de 1–2 páginas y comparar precios manualmente.
- El sistema sigue usando OCR/Tesseract como apoyo para páginas sin texto nativo.
- La clasificación nutricional es heurística; no equivale a una base de datos nutricional verificada.
- Antes de publicar datos, revisar `validar_ofertas.py` y muestras del folleto.


## Validación integrada de Aldi (sin IA ni OCR)

El workflow manual `Diagnostico Aldi y extraccion` conserva la descarga del PDF oficial,
ejecuta `aldi_extractor.py` sobre las páginas 5, 8, 10, 12 y 43 y publica un único
artifact `resultados-aldi-diagnostico-y-extraccion` con el diagnóstico y los candidatos.
También ejecuta los tests unitarios del extractor.

Esta validación es independiente del workflow `Actualizar Folletos FitCart`:
no modifica `scraper.py`, `app.js`, `index.html`, `ofertas.json`, ni la lógica de Lidl y DIA.
Los candidatos de Aldi siguen marcados para revisión visual y no se importan automáticamente
a `ofertas.json`.
