# Rock and Run · mapa de carreras

Web estática (GitHub Pages) con el mapa de las carreras del canal [@JavierSanGon](https://www.youtube.com/@JavierSanGon).

## Cómo se actualiza

Cada día, GitHub Actions (`.github/workflows/update.yml`) ejecuta `scripts/update.py`, que:

1. Lee los últimos vídeos del canal (no los Shorts).
2. Añade los nuevos a `data/races.json`, deduciendo el pueblo del título o la descripción.
3. Busca en OpenStreetMap las coordenadas de los pueblos nuevos y las guarda en `data/places.json`.

## Corregir a mano (desde la web de GitHub, con el lápiz ✏️)

- **Vídeo en el pueblo equivocado o sin ubicar** (`"place": null`): cambia `place` en `data/races.json`.
- **Pueblo mal situado en el mapa** (p. ej. hay dos pueblos con el mismo nombre): corrige sus `[latitud, longitud]` en `data/places.json`. Las coordenadas salen de Google Maps (clic derecho en el sitio).
- **Vídeo que no es una carrera**: pon `"skip": true` en vez de `"place"`.

## Formulario de contacto

Funciona con Formspree (formulario `xgayzgln`, configurado en el `action` del `<form>` de `index.html`).

## Probar en local

```
python -m http.server 8765
```
y abrir http://localhost:8765
