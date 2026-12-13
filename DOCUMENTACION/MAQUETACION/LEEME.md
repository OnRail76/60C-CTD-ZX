# Reconstrucción editorial

La edición impresa se ha construido a partir de las fuentes V0.28, los SCR oficiales, capturas funcionales y arte de preproducción. Requiere Python 3, ReportLab, Pillow, NumPy y las familias Lato y DejaVu Serif instaladas (no se distribuyen fuentes de sistema).

En Linux, desde la raíz de la distribución:

```bash
export CENT_ATLAS_SRC="$PWD/FUENTES/60CENT_V0.28"
export CENT_ATLAS_ART="$PWD/ARTE/REFERENCIAS_ATLAS"
export CENT_ATLAS_COVER="$PWD/ARTE/60CENT_V1.0_CARATULA_OFICIAL.png"
export CENT_ATLAS_BASE="$PWD/ARTE/RECONSTRUCCION_ATLAS"
mkdir -p "$CENT_ATLAS_BASE"
cp -r ARTE/CAPTURAS_V028 "$CENT_ATLAS_BASE/capturas"
python DOCUMENTACION/MAQUETACION/build_book.py
```

La salida se guarda en `ARTE/RECONSTRUCCION_ATLAS/out/`. Se pueden regenerar las capturas con `capture.py`, usando el PYTHONPATH de `FASEn/src` y pasando una carpeta de salida por fase. El intérprete funcional no es Fuse ni prueba temporal de hardware. Las ilustraciones conceptuales del libro no son capturas.
