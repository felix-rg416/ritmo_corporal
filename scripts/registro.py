# ============================================================
#  REGISTRO DE PARTICIPANTES (se guarda en disco, dura toda la exhibición)
# ============================================================
#   registro/participantes.csv      una fila por persona (abre en Excel)
#   registro/figuras/persona_0001.png      captura de la figura (fondo transparente)
#   registro/miniaturas/persona_0001.png   versión chica, para las grillas
#
# El número de persona lo lleva Touch (el Arduino vuelve a 1 al reiniciarse).
# Para empezar de cero: mover/renombrar la carpeta registro/ (no se borra sola).
# ============================================================
import csv
import os

CARPETA = 'registro'
CSV = 'participantes.csv'
MINIATURA = (162, 200)     # ancho, alto de las miniaturas
RECORTE = (0.03, 0.97, 0.05, 0.92)   # zona del cuerpo en la captura: x0, x1, y0, y1

CAMPOS = ['id', 'fecha_hora', 'p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7', 'p8', 'p9',
          'puntaje_encuesta', 'habitos', 'color', 'cabeza', 'puntaje_juego', 'pose',
          'capacidad', 'corazon', 'bpm_limite', 'bpm_max_juego', 'sup_ventana',
          'sup_total', 'aciertos', 'errores', 'omitidos', 'precision_pct',
          'reaccion_prom_ms', 'captura']


def ruta(*partes):
    return os.path.join(project.folder, CARPETA, *partes)


def _carpetas():
    for sub in ('', 'figuras', 'miniaturas', 'grillas'):
        os.makedirs(ruta(sub), exist_ok=True)


def leer():
    """Lista de participantes (dicts), del más antiguo al más reciente."""
    _carpetas()
    if not os.path.isfile(ruta(CSV)):
        return []
    with open(ruta(CSV), newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def siguiente_id():
    ids = [int(r['id']) for r in leer() if r.get('id', '').isdigit()]
    return (max(ids) + 1) if ids else 1


def guardar(fila):
    _carpetas()
    nuevo = not os.path.isfile(ruta(CSV))
    with open(ruta(CSV), 'a', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS, extrasaction='ignore')
        if nuevo:
            w.writeheader()
        w.writerow(fila)
    debug('[Registro] guardado participante', fila.get('id'))


def nombre_captura(pid):
    return 'persona_%04d.png' % int(pid)


def guardar_captura(top, pid):
    """Guarda la figura (PNG transparente) y su miniatura."""
    import cv2
    _carpetas()
    nombre = nombre_captura(pid)
    top.save(ruta('figuras', nombre))
    img = cv2.imread(ruta('figuras', nombre), cv2.IMREAD_UNCHANGED)
    if img is not None:
        h, w = img.shape[:2]
        x0, x1, y0, y1 = RECORTE
        img = img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
        mini = cv2.resize(img, MINIATURA, interpolation=cv2.INTER_AREA)
        cv2.imwrite(ruta('miniaturas', nombre), mini)
    return nombre
