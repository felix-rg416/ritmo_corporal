# ============================================================
#  PANEL DE PRUEBAS DE LA FIGURA (no toca la instalación)
# ============================================================
# Botones: cabeza (cono / cubo) · color (rojo / amarillo / verde) ·
# pose (1 / 2 / 3). El llenado sigue la posición X del mouse
# (container_figura/limit_mouse_x): izquierda = vacío, derecha = lleno.
#
# Usa los mismos modelos 3D de container_figura/geo_poses (no los copia),
# la misma cámara y la misma luz.
# Abrir en ventana: window_pruebas -> Open (o clic derecho > View).
# ============================================================

C = me.parent()
P = parent.Project
FIG = P.op('container_figura')

CABEZAS = ('cono', 'cubo')
COLORES = {'rojo': 'constant_color_bajo', 'amarillo': 'constant_color_medio',
           'verde': 'constant_color_alto'}


def _estado():
    # Lo que manda son los menús de la página "Pruebas" del container
    return {'cabeza': C.par.Cabeza.eval(), 'color': C.par.Color.eval(), 'pose': int(C.par.Pose.eval())}


def _rgb(nombre):
    c = P.op('container_color_encuesta/' + COLORES[nombre])
    return c.par.colorr.eval(), c.par.colorg.eval(), c.par.colorb.eval()


def aplicar():
    e = _estado()
    # Modelo: el mismo archivo que usa la instalación
    C.op('geo_prueba/select_figura').par.sop = FIG.op('geo_poses/filein_%s%d' % (e['cabeza'], e['pose'])).path
    # Color
    r, g, b = _rgb(e['color'])
    col = C.op('constant_color')
    col.par.colorr, col.par.colorg, col.par.colorb = r, g, b
    # Altura del cuerpo de esa pose (pies -> cabeza) para el llenado
    fila = (0 if e['cabeza'] == 'cono' else 3) + e['pose'] - 1 + 1
    t = FIG.op('table_alto_figura')
    k = C.op('constant_alturas')
    k.par.const0value = float(t[fila, 'y0'])
    k.par.const1value = float(t[fila, 'y1'])
    # Botones: el elegido se ve encendido
    for nombre in CABEZAS:
        _pintar('button_' + nombre, nombre == e['cabeza'])
    for nombre in COLORES:
        _pintar('button_' + nombre, nombre == e['color'], _rgb(nombre))
    for i in (1, 2, 3):
        _pintar('button_pose%d' % i, i == e['pose'])


def _pintar(nombre, elegido, rgb=(0.33, 0.85, 0.93)):
    b = C.op('container_botones/' + nombre)
    k = 1.0 if elegido else 0.3
    b.par.colorr, b.par.colorg, b.par.colorb = [v * k for v in rgb]


def elegir(boton):
    """boton: nombre del buttonCOMP clicado (button_cono, button_rojo, button_pose2...)"""
    # El botón solo cambia el menú; el cambio del menú llama a aplicar()
    n = boton.replace('button_', '')
    if n in CABEZAS:
        C.par.Cabeza = n
    elif n in COLORES:
        C.par.Color = n
    elif n.startswith('pose'):
        C.par.Pose = n[4:]
