# Demo Vercel - Control Financiero

Versión demo, sin base de datos. Misma interfaz que la app principal.

## Cómo desplegar

Desde la carpeta `demo_vercel`:

```
vercel --prod
```

## Advertencia

Los datos viven en memoria. Se borran al reiniciar el servidor o cuando la función de Vercel se duerme. Al arrancar, la demo carga 4 movimientos de ejemplo del mes actual.

## Local

```
python -m pip install -r requirements.txt
python app.py
```

Luego abrir http://localhost:5000
