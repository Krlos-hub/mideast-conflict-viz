# Oriente Medio en Llamas · 2015–2026

Visualización interactiva de una década de conflicto en Oriente Medio, realizada como práctica de la asignatura de **Visualización de Datos** (UOC).

🔗 **[Ver la visualización en vivo](https://TU-USUARIO.github.io/mideast-conflict-viz/)**

---

## Descripción

Narrativa de datos en formato *scrollytelling* que responde seis preguntas clave sobre el conflicto en Oriente Medio a través de visualizaciones interactivas:

| Sección | Pregunta |
|---|---|
| 🗺️ El Mapa | ¿Dónde se concentra el conflicto geográficamente? |
| 📈 Las Tres Oleadas | ¿Cómo ha evolucionado la intensidad a lo largo del tiempo? |
| 🔍 Anatomía del conflicto | ¿Qué tipo de violencia predomina en cada país? |
| 💀 Coste humano | ¿Dónde es más letal cada incidente? |
| 💰 GDP vs Conflicto | ¿El desarrollo económico protege de la violencia? |
| 🏷️ Tipologías | ¿Qué perfiles de conflicto podemos identificar? |

## Tecnologías

- **HTML / CSS / JavaScript** — sin framework, sin build step
- **[Plotly.js 2.29](https://plotly.com/javascript/)** — gráficos interactivos (área apilada, barras, scatter, burbujas)
- **[Leaflet.js 1.9](https://leafletjs.com/)** — mapa de burbujas geolocalizadas
- **Python + pandas** — preparación y agregación de datos

## Datos

| Fuente | Descripción |
|---|---|
| **ACLED** | Dataset principal: eventos de conflicto por semana, país y subregión (2014–2026) |
| **World Bank Open Data** | Población y PIB per cápita por país (~2023) |

### Variables derivadas calculadas
- **Letalidad media**: `fatalities / events` por país
- **Eventos por 100.000 hab.**: normaliza el volumen de conflicto por población
- **Índice de intensidad**: combinación ponderada de fatalidades y eventos (60/40)
- **Exposición relativa**: `population_exposure / población_total`

## Estructura del proyecto

```
mideast-conflict-viz/
├── index.html              # Visualización principal (autocontenida)
├── prepare_data.py         # Script de preparación de datos
├── data/
│   ├── summary_stats.json
│   ├── by_country_year.json
│   ├── by_country_eventtype.json
│   ├── monthly_timeline.json
│   ├── country_metrics.json
│   ├── geo_bubbles.json
│   └── key_events.json
└── README.md
```

## Reproducir localmente

```bash
# 1. Clonar el repositorio
git clone https://github.com/TU-USUARIO/mideast-conflict-viz.git
cd mideast-conflict-viz

# 2. (Opcional) Regenerar los datos desde el Excel original
pip install pandas openpyxl
# Coloca MIDLEEASTCONFLICTS.xlsx en la carpeta padre y ejecuta:
python prepare_data.py

# 3. Servir localmente (requiere un servidor HTTP por las peticiones fetch)
python -m http.server 3050
# Abre http://localhost:3050 en el navegador
```

> ⚠️ No abrir `index.html` directamente desde el sistema de archivos (protocolo `file://`).
> Los datos se cargan con `fetch()` y requieren un servidor HTTP.

## Deploy en GitHub Pages

```bash
# 1. Crear repositorio público en GitHub

# 2. Inicializar git y subir
git init
git add .
git commit -m "Initial commit: Middle East conflicts visualization"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/mideast-conflict-viz.git
git push -u origin main

# 3. Activar GitHub Pages
# GitHub → Settings → Pages → Source: Deploy from branch → main → / (root) → Save
```

La visualización estará disponible en `https://TU-USUARIO.github.io/mideast-conflict-viz/` en 1-2 minutos.

## Licencia

MIT License — ver [LICENSE](LICENSE)

---

*Práctica 1 · Visualización de Datos · UOC · 2026*
