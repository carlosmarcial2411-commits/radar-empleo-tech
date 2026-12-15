# Radar de empleo tech

[![CI](https://github.com/carlosmarcial2411-commits/radar-empleo-tech/actions/workflows/ci.yml/badge.svg)](https://github.com/carlosmarcial2411-commits/radar-empleo-tech/actions/workflows/ci.yml)
[![Actualización semanal](https://github.com/carlosmarcial2411-commits/radar-empleo-tech/actions/workflows/actualizar.yml/badge.svg)](https://github.com/carlosmarcial2411-commits/radar-empleo-tech/actions/workflows/actualizar.yml)

Qué tecnologías se piden, cuánto se paga y cuánto trabajo remoto hay en las ofertas tech de Latinoamérica, con datos públicos de [Get on Board](https://www.getonbrd.com). Se actualiza solo todos los lunes.

**Tablero en vivo:** [carlosmarcial2411-commits.github.io/radar-empleo-tech](https://carlosmarcial2411-commits.github.io/radar-empleo-tech/)

## Qué muestra

- Tecnologías más pedidas y qué porcentaje de ofertas las pide.
- Sueldo bruto mensual en USD por seniority y por tecnología: mediana y rango del percentil 25 al 75.
- Modalidad de trabajo (remoto global, remoto local, híbrido, presencial) y país de las empresas que contratan.
- Un foco en Python: cuánto se pide, cuánto paga y con qué tecnologías viene.
- La evolución semana a semana.

## Cómo funciona

```
API pública de Get on Board ──> recolector (httpx) ──> normalización ──> análisis (pandas) ──> docs/data/*.json ──> tablero (GitHub Pages)
```

1. **Recolección** (`radar/api.py`): recorre todas las páginas de 7 categorías tecnológicas. Hace una pausa de 0,5 s entre pedidos (la API permite 20 cada 5 segundos) y, ante un `429`, espera lo que indica `Retry-After`.
2. **Normalización** (`radar/normalizar.py`): convierte cada oferta en un registro plano: seniority, rango de sueldo, modalidad, país de la empresa y tecnologías. Las ofertas repetidas entre categorías se cuentan una sola vez.
3. **Análisis** (`radar/analisis.py`): calcula porcentajes, medianas y percentiles con pandas. Un grupo muestra sueldo solo si tiene al menos 8 sueldos publicados.
4. **Historial** (`radar/historial.py`): guarda una fila de indicadores por semana.
5. **Automatización** (`.github/workflows/actualizar.yml`): GitHub Actions corre todo cada lunes, guarda los datos nuevos y publica el tablero.

## Uso de los datos

El proyecto sigue las [condiciones de la API pública de Get on Board](https://www.getonbrd.com/help/how-can-i-use-get-on-board-public-api-to-show-jobs-on-my-site):

- Solo se publican **estadísticas agregadas**: ninguna oferta individual se guarda en el repositorio.
- Cada estadística muestra a Get on Board como fuente, con enlace a getonbrd.com.
- El análisis es propio; Get on Board no respalda este proyecto.
- Los tests usan ofertas inventadas, con la misma forma que la API.

## Correrlo en tu computadora

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux / macOS
pip install -r requirements.txt -r requirements-dev.txt
python -m radar actualizar --salida docs/data
python -m http.server -d docs  # y abrí http://localhost:8000
```

## Tests

```bash
pytest
ruff check .
```

Los tests simulan la API con `httpx.MockTransport`: paginación, reintentos ante `429`, errores, normalización, cálculos y el historial.

## Tecnologías

Python 3.12 · httpx · pandas · pytest · Ruff · GitHub Actions · GitHub Pages · HTML, CSS y JavaScript sin librerías.

## Autor

Carlos Valentin Reta Marcial · [Portfolio](https://carlosmarcial2411-commits.github.io) · [LinkedIn](https://www.linkedin.com/in/carlos-valentin-reta-marcial-a3604b28a)
