# ============================================================
#  RESULTADOS DEL JUEGO (después de la línea DATA del Arduino)
# ============================================================
# Secuencia (segundos desde que termina el juego):
#   0   - 1    el corazón se transforma en su símbolo (en el cuadro)
#   1   - 2.2  el símbolo vuelve al pecho de la figura
#   2.2 - 3    se va la interfaz del juego
#   3   -> "Resultados Finales": figura + panel "Tu puntaje"   (DUR_FINALES)
#   ...  -> "Comparación con persona físicamente activa":
#           tú + tus íconos · la figura ideal + su descripción (DUR_COMPARACION)
#   después -> visualizaciones (flujo)
#
# La usa flujo:   mostrar(r)   con r = dict (ver resultados() en flujo)
#                 DURACION_TOTAL
# La usa ui_juego: figura_estado(t), t(), simbolo_*()
#
# CAMBIAR: duraciones abajo · posiciones en LAYOUT (píxeles de la
# zona de 1280x682, origen al centro; se escalan solas)
# ============================================================

C = me.parent()
P = parent.Project
IMG = 'assets/imagenes/'

# ---------- Duraciones (segundos) ----------
T_SIMBOLO = (0.0, 1.0)       # corazón -> símbolo
T_AL_PECHO = (1.0, 2.2)      # símbolo vuelve al pecho
T_SALE_INTERFAZ = (2.2, 3.0) # se va la interfaz del juego / entra "Resultados Finales"
DUR_FINALES = 6              # "Resultados Finales"
DUR_COMPARACION = 6          # "Comparación con persona físicamente activa"
T_CAMBIO = 0.8               # duración del paso entre las dos pantallas
# ---------- Pantallas de grilla (tú grande a la izquierda + las demás personas) ----------
DUR_PANTALLA = 6
# (categoría, título). Para activar más pantallas, descomenta su línea.
#   (tipo, categoría). Tipos de visualización:
#     'grupos'  : 2 grupos lado a lado con su porcentaje (ej. con / sin disposición)
#     'filtro'  : solo las personas de tu misma categoría (mosaico)
#     'ranking' : todas ordenadas en un eje 0-100 según el puntaje del juego
#     'todas'   : todas las personas (mosaico)
#   Para quitar una pantalla, coméntala con #.
PANTALLAS_GRILLA = [
    ('grupos', 'cabeza'),          # disposición al ejercicio (pregunta 9)
    ('filtro', 'color'),           # hábitos de salud (encuesta)
    ('grupos', 'pose'),            # capacidad presionando botones (juego de ritmo)
    ('grupos', 'corazon'),         # cómo sube la frecuencia cardiaca
    # ('ranking', 'puntaje_juego'),  # capacidad en un eje 0-100 (desactivada)
    ('todas', None),
]
# Títulos (lo que SIGNIFICA cada cosa, no lo que se ve). {n} = cantidad.
TITULO_GRUPOS = {'cabeza': '¿Tienen disposición al ejercicio? · {n} personas',
                 'pose': 'Capacidad presionando botones · {n} personas',
                 'corazon': '¿Cómo sube su frecuencia cardiaca? · {n} personas'}
# Grupos de cada categoría: (valor en el CSV, nombre que se muestra)
GRUPOS = {'cabeza': (('cono', 'Con disposición'), ('cubo', 'Sin disposición')),
          'pose': (('1', 'Baja'), ('2', 'Media'), ('3', 'Buena')),
          'corazon': (('paulatino', 'Paulatino'), ('repentino', 'Repentino'))}
TITULO_FILTRO = {'color': {'rojo': 'Personas con malos hábitos, como tú · {n}',
                           'amarillo': 'Personas con hábitos regulares, como tú · {n}',
                           'verde': 'Personas con buenos hábitos, como tú · {n}'}}
TITULO_RANKING = 'Capacidad física en el juego · {n} personas'
TITULO_TODAS = 'Todas las personas que han participado · {n}'
FUENTE_GRILLA = 'assets/fuentes/Quicksand-Bold.ttf'
GRILLA_AREA = (180, -40, 880, 520)   # centro x, centro y, ancho, alto (zona 1280x682)
GRILLA_RES = 2                       # el mosaico se arma al doble (más nítido)
GRILLA_PASO = 0.8                    # separación entre columnas (1 = sin traslape)
GRILLA_COLUMNA_1 = 2                 # figuras en la primera columna (las más recientes)

INICIO_FINALES = T_SALE_INTERFAZ[1]
INICIO_COMPARACION = INICIO_FINALES + DUR_FINALES
INICIO_GRILLA = INICIO_COMPARACION + DUR_COMPARACION
DURACION_TOTAL = INICIO_GRILLA + DUR_PANTALLA * len(PANTALLAS_GRILLA)

TITULO_FINALES = 'Resultados Finales'
TITULO_COMPARACION = 'Comparación con persona físicamente activa'

# ---------- Layout (zona de referencia 1280 x 682 = 122 x 65 cm, origen al centro) ----------
REF_ALTO = 682                         # si cambia la resolución, todo se escala solo
TITULO = (0, 312, 54, 36)              # x, y, alto barra, tamaño letra
FILAS_Y = (115, 10, -95, -200)         # alto de cada fila (cabeza, corazón, relleno, color)
PILL_LETRA = (21, 17)                  # letra de las píldoras (1 línea, 2 líneas)
# Resultados Finales
FIG_FINALES = (-190, -40, 540)         # x, y, alto del cuerpo
PILL_FINALES = (290, 222, 270, 44, 'Tu puntaje')   # en mostrar() se agrega el puntaje del juego
PANEL_FINALES = (290, -42, 440, 430)
ICONO_FINALES_X = 135
TEXTO_FINALES_X = 335
# Comparación
FIG_COMP = (-460, -40, 480)
PILL_COMP = (-225, 222, 230, 44, 'Tu puntaje')     # en mostrar() se agrega el puntaje del juego
COLUMNA_COMP = (-225, -42, 96, 430)
FIG_IDEAL = (45, -48, 400)          # más chica: con los brazos arriba es más alta
PILL_IDEAL = (425, 218, 320, 56, 'Puntaje persona\nfísicamente activa')
PANEL_IDEAL = (425, -42, 400, 430)
ICONO_IDEAL_X = 280
TEXTO_IDEAL_X = 460
ICONO = 64                              # tamaño de los íconos
# Recorte del ícono de la cabeza (Assets-10 = triángulo, Assets-15 = cubo): cuadrado y
# centrado en la figura (el triángulo viene un poco corrido en su imagen).
# (izquierda, derecha, abajo, arriba) en fracción de la imagen
CROP_CONO = (0.210, 0.732, 0.240, 0.839)
CROP_CUBO = (0.231, 0.753, 0.197, 0.796)
TEXTO = (290, 84, 22)                   # caja de texto: ancho, alto, letra

CIAN = (0.33, 0.85, 0.93)

# ---------- Textos de cada fila ----------
TXT_CABEZA = {True: 'Sí hay disposición\nal ejercicio', False: 'No hay disposición\nal ejercicio'}
TXT_CORAZON = {'paulatino': 'Aumento paulatino\nde f. cardiaca', 'repentino': 'Aumento repentino\nde f. cardiaca'}
TXT_CAPACIDAD = ('Capacidad física\nbaja', 'Capacidad física\nmedia', 'Capacidad física\nbuena')
TXT_HABITOS = ('Malos hábitos\ndiarios', 'Regulares hábitos\ndiarios', 'Buenos hábitos\ndiarios')
ESFERAS = ('AssetsRojo.png', 'AssetsAmarillo-05.png', 'AssetsVerde.png')

# ---------- Íconos de tu compañera (PNG 512x512, fondo transparente) ----------
# Si el archivo existe se usa; si no, se usa la versión dibujada en Touch.
# Carpeta: assets/imagenes/resultados/
#   corazon_paulatino_rojo.png   corazon_paulatino_amarillo.png   corazon_paulatino_verde.png
#   corazon_repentino_rojo.png   corazon_repentino_amarillo.png   corazon_repentino_verde.png
#   bateria_baja_rojo.png   bateria_media_rojo.png   bateria_buena_rojo.png
#   bateria_baja_amarillo.png   bateria_media_amarillo.png   bateria_buena_amarillo.png
#   bateria_baja_verde.png   bateria_media_verde.png   bateria_buena_verde.png
# (la figura ideal usa corazon_paulatino_verde y bateria_buena_verde)
CARPETA_ICONOS = 'assets/imagenes/resultados/'
COLORES_NOMBRE = ('rojo', 'amarillo', 'verde')          # = hábitos bajo, medio, alto
BATERIA_NOMBRE = ('baja', 'media', 'buena')             # = capacidad física


def W():
    return int(P.op('table_medidas')['ancho_px', 1])


def H():
    return int(P.op('table_medidas')['banda_px', 1])


def _k():
    return H() / float(REF_ALTO)


def _s(t, ab):
    a, b = ab
    x = min(max((t - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def t():
    return C.op('null_reloj')['timer_seconds'].eval()


# ============================================================
#  Animación (expresiones)
# ============================================================
def _activo():
    # solo durante los resultados (ui_juego en fase 1)
    return P.op('base_ui_juego/constant_vivo')['fase'].eval() == 1


def a_finales():
    if not _activo():
        return 0.0
    tt = t()
    return _s(tt, T_SALE_INTERFAZ) * (1 - _s(tt, (INICIO_COMPARACION, INICIO_COMPARACION + T_CAMBIO / 2)))


def a_comparacion():
    if not _activo():
        return 0.0
    tt = t()
    fin = (INICIO_GRILLA, INICIO_GRILLA + T_CAMBIO / 2) if PANTALLAS_GRILLA else (999, 1000)
    return _s(tt, (INICIO_COMPARACION + T_CAMBIO / 2, INICIO_COMPARACION + T_CAMBIO)) * (1 - _s(tt, fin))


def a_grilla(i):
    if not _activo() or i >= len(PANTALLAS_GRILLA):
        return 0.0
    tt = t()
    ini = INICIO_GRILLA + i * DUR_PANTALLA
    a = _s(tt, (ini + T_CAMBIO / 2, ini + T_CAMBIO))
    if i < len(PANTALLAS_GRILLA) - 1:
        fin = ini + DUR_PANTALLA
        a *= 1 - _s(tt, (fin, fin + T_CAMBIO / 2))
    return a


def a_titulo():
    return _s(t(), T_SALE_INTERFAZ) if _activo() else 0.0


def titulo():
    tt = t()
    if PANTALLAS_GRILLA and tt >= INICIO_GRILLA + T_CAMBIO / 2:
        i = min(int((tt - INICIO_GRILLA - T_CAMBIO / 2) // DUR_PANTALLA), len(PANTALLAS_GRILLA) - 1)
        return C.fetch('titulos_grilla', [p[1] for p in PANTALLAS_GRILLA])[i]
    return TITULO_COMPARACION if tt >= INICIO_COMPARACION + T_CAMBIO / 2 else TITULO_FINALES


def figura_estado(juego):
    """Posición del cuerpo del jugador: (x, y, alto_cuerpo) en px de la franja.
    juego = posición durante el juego (la da ui_juego)."""
    k = _k()
    tt = t()
    fin = (FIG_FINALES[0] * k, FIG_FINALES[1] * k, FIG_FINALES[2] * k)
    comp = (FIG_COMP[0] * k, FIG_COMP[1] * k, FIG_COMP[2] * k)
    a = _s(tt, T_SALE_INTERFAZ)
    b = _s(tt, (INICIO_COMPARACION, INICIO_COMPARACION + T_CAMBIO))
    pos = [juego[i] + (fin[i] - juego[i]) * a for i in range(3)]
    return tuple(pos[i] + (comp[i] - pos[i]) * b for i in range(3))


def ideal(par):
    # La figura ideal, mismo encuadre que la del jugador
    k = _k()
    cuerpo = C.fetch('cuerpo', 0.71)
    asp = C.fetch('asp', 0.75)
    x, y, alto = FIG_IDEAL[0] * k, FIG_IDEAL[1] * k, FIG_IDEAL[2] * k
    hh = alto / cuerpo
    medio_y = C.fetch('medio_y', 0.5)
    y_img = y + (medio_y - 0.5) * hh
    w, h = W(), H()
    return {'tx': x / w, 'ty': y_img / h, 'sx': hh * asp / w, 'sy': hh / h}[par]


def simbolo_ideal(par):
    k = _k()
    cuerpo = C.fetch('cuerpo', 0.71)
    asp = C.fetch('asp', 0.75)
    pecho = C.fetch('pecho_render', (0.56, 0.33))
    medio_y = C.fetch('medio_y', 0.5)
    x, y, alto = FIG_IDEAL[0] * k, FIG_IDEAL[1] * k, FIG_IDEAL[2] * k
    hh = alto / cuerpo
    y_img = y + (medio_y - 0.5) * hh
    cx = x + (pecho[0] - 0.5) * hh * asp
    cy = y_img + (0.5 - pecho[1]) * hh
    d = 0.09 * alto
    w, h = W(), H()
    return {'tx': cx / w, 'ty': cy / h, 'sx': d / w, 'sy': d / h}[par]


def captura_simbolo(par):
    # símbolo del corazón en el pecho, dentro de la captura (600x800 del render)
    fx, fy = C.fetch('pecho_render', (0.56, 0.33))
    d = 0.09 * C.fetch('cuerpo', 0.71)      # en fracción del alto del render
    return {'tx': fx - 0.5, 'ty': 0.5 - fy, 'sx': d * 800 / 600, 'sy': d}[par]


# ============================================================
#  API
# ============================================================
def mostrar(r):
    """r: cubo (bool), corazon ('paulatino'|'repentino'), capacidad (0-2),
    habitos (0-2), color (r, g, b)"""
    # íconos del jugador
    C.op('moviefilein_cabeza').par.file = IMG + ('Assets-15.png' if r['cubo'] else 'Assets-10.png')
    _recortar_cabeza('crop_cabeza', CROP_CUBO if r['cubo'] else CROP_CONO)
    _recortar_cabeza('crop_cabeza_ideal', CROP_CONO)            # la ideal siempre es triángulo
    C.op('moviefilein_color').par.file = IMG + ESFERAS[r['habitos']]
    _set_simbolo('simbolo_jugador', r['corazon'], r['color'])      # versión dibujada
    _set_relleno('relleno_jugador', r['capacidad'], r['color'])
    color = COLORES_NOMBRE[r['habitos']]
    _usar_archivo('simbolo_jugador', 'corazon_%s_%s.png' % (r['corazon'], color))
    _usar_archivo('relleno_jugador', 'bateria_%s_%s.png' % (BATERIA_NOMBRE[r['capacidad']], color))
    _usar_archivo('simbolo_ideal', 'corazon_paulatino_verde.png')
    _usar_archivo('relleno_ideal', 'bateria_buena_verde.png')
    # textos del jugador (Resultados Finales)
    textos = (TXT_CABEZA[not r['cubo']], TXT_CORAZON[r['corazon']],
              TXT_CAPACIDAD[r['capacidad']], TXT_HABITOS[r['habitos']])
    for i, txt in enumerate(textos):
        C.op('text_fila%d' % (i + 1)).par.text = txt
    # "Tu puntaje: 70" (puntaje del juego de ritmo) en Resultados Finales
    C.op('text_pill_finales').par.text = '%s: %d' % (PILL_FINALES[4], int(r.get('puntaje', 0)))
    C.op('text_pill_jugador').par.text = '%s: %d' % (PILL_COMP[4], int(r.get('puntaje', 0)))   # Comparación
    C.op('timer_reloj').par.start.pulse()


def _recortar_cabeza(nombre, recorte):
    c = C.op(nombre)
    c.par.cropleft, c.par.cropright, c.par.cropbottom, c.par.croptop = recorte


def _usar_archivo(nombre, archivo):
    # switch 0 = dibujado en Touch · 1 = PNG de la carpeta (si existe)
    import os
    ruta = CARPETA_ICONOS + archivo
    existe = os.path.isfile(os.path.join(project.folder, ruta))
    if existe:
        C.op('moviefilein_' + nombre).par.file = ruta
    C.op(nombre).par.index = 1 if existe else 0


def _set_simbolo(prefijo, tipo, color):
    C.op(prefijo + '_circulo').par.fillcolorr, C.op(prefijo + '_circulo').par.fillcolorg, \
        C.op(prefijo + '_circulo').par.fillcolorb = color
    C.op(prefijo + '_switch').par.index = 0 if tipo == 'paulatino' else 1


def _set_relleno(prefijo, nivel, color):
    for i in range(3):
        b = C.op('%s_barra%d' % (prefijo, i + 1))
        b.par.fillcolorr, b.par.fillcolorg, b.par.fillcolorb = color
        b.par.fillalpha = 1 if i <= nivel else 0.15


# ============================================================
#  Layout
# ============================================================
def _poner(trans, x, y, ancho, alto):
    w, h = W(), H()
    trans.par.sx, trans.par.sy = ancho / w, alto / h
    trans.par.tx, trans.par.ty = x / w, y / h


def _rect(nombre, x, y, ancho, alto, radio=None):
    k = _k()
    r = C.op(nombre)
    r.par.centerx, r.par.centery = x * k, y * k
    r.par.sizex, r.par.sizey = ancho * k, alto * k
    r.par.cornerradius = (radio if radio is not None else min(ancho, alto) / 2) * k


def layout():
    w, h, k = W(), H(), _k()
    for o in C.findChildren(depth=1):
        if o.family == 'TOP' and o.OPType in ('transformTOP', 'rectangleTOP', 'textTOP', 'rampTOP') \
                and not o.name.startswith(('simbolo_', 'relleno_', 'transform_captura',
                                           'text_fila', 'text_ideal')):
            o.par.outputresolution = 'custom'
            o.par.resolutionw, o.par.resolutionh = w, h

    # medidas de la figura (las calcula ui_juego al medir el render)
    U = P.op('base_ui_juego')
    for clave in ('cuerpo', 'asp', 'medio_y', 'pecho_render'):
        if U.fetch(clave, None) is not None:
            C.store(clave, U.fetch(clave))

    # Barra de título
    x, y, alto, tam = TITULO
    m = C.op('rectangle_mask_titulo')
    m.par.sizex, m.par.sizey = w, alto * k
    m.par.centery = y * k
    tt = C.op('text_titulo')
    tt.par.fontsizex = tam * k
    tt.par.positiony = y * k

    # Píldoras y paneles
    for nombre, (px, py, pw, ph, txt) in (('pill_finales', PILL_FINALES), ('pill_jugador', PILL_COMP),
                                          ('pill_ideal', PILL_IDEAL)):
        _rect('rectangle_' + nombre, px, py, pw, ph)
        t_ = C.op('text_' + nombre)
        t_.par.text = txt
        t_.par.positionx, t_.par.positiony = px * k, py * k
        t_.par.fontsizex = (PILL_LETRA[1] if '\n' in txt else PILL_LETRA[0]) * k
    _rect('rectangle_panel_finales', *PANEL_FINALES, radio=34)
    _rect('rectangle_columna_jugador', *COLUMNA_COMP)
    _rect('rectangle_panel_ideal', *PANEL_IDEAL, radio=34)

    # Íconos: (fuente, lista de (transform, x))
    iconos = (('cabeza', 0), ('simbolo', 1), ('relleno', 2), ('color', 3))
    for nombre, fila in iconos:
        y = FILAS_Y[fila] * k
        tam = ICONO * k
        _poner(C.op('transform_%s_finales' % nombre), ICONO_FINALES_X * k, y, tam, tam)
        _poner(C.op('transform_%s_jugador' % nombre), COLUMNA_COMP[0] * k, y, tam, tam)
        _poner(C.op('transform_%s_ideal' % nombre), ICONO_IDEAL_X * k, y, tam, tam)

    # Textos de las filas (cajas de texto propias, luego se ubican)
    tw, th, tl = TEXTO
    for i in range(4):
        for pre, tx in (('text_fila%d', TEXTO_FINALES_X), ('text_ideal%d', TEXTO_IDEAL_X)):
            src = C.op(pre % (i + 1))
            src.par.outputresolution = 'custom'
            src.par.resolutionw, src.par.resolutionh = int(tw * k), int(th * k)
            src.par.fontsizex = tl * k
            _poner(C.op('transform_' + (pre % (i + 1))), tx * k, FILAS_Y[i] * k, tw * k, th * k)

    # Grillas
    for i in range(1, 7):                  # hasta 6 pantallas de visualización
        if C.op('transform_grilla%d' % i) is not None:
            _poner(C.op('transform_grilla%d' % i), GRILLA_AREA[0] * k, GRILLA_AREA[1] * k,
                   GRILLA_AREA[2] * k, GRILLA_AREA[3] * k)

    # Figura ideal y su símbolo
    for p in ('tx', 'ty', 'sx', 'sy'):
        getattr(C.op('transform_ideal').par, p).expr = "op('script_ui').module.ideal('%s')" % p
        getattr(C.op('transform_pecho_ideal').par, p).expr = "op('script_ui').module.simbolo_ideal('%s')" % p


# ============================================================
#  Grillas (mosaicos armados con OpenCV a partir de las miniaturas)
# ============================================================
def _columnas(n, aw, ah, asp):
    """Columnas de izquierda a derecha: cada una con más figuras (más chicas).
    Las más recientes quedan grandes y cerca de la persona."""
    mejor = None
    for inicio in range(GRILLA_COLUMNA_1, 60):
        for inc in (1, 2, 3, 5, 8):
            cols, quedan, k, x = [], n, 0, 0.0
            while quedan > 0:
                cant = inicio + inc * k
                h = ah / cant
                w = h * asp
                cols.append((x, cant, h, w))
                quedan -= cant
                x += w * GRILLA_PASO
                k += 1
            ancho = x + (cols[-1][3] * (1 - GRILLA_PASO) if cols else 0)
            mejor = cols
            if ancho <= aw:
                return cols
    return mejor


def _np():
    import numpy as np
    return np


def _lienzo(aw, ah):
    np = _np()
    return np.zeros((int(ah), int(aw), 4), np.float32)     # BGRA premultiplicado


def _pegar(lienzo, img, x, y, premult=False, alfa=1.0):
    """Pega img (RGBA float 0-1, BGRA como OpenCV, de arriba hacia abajo) en el lienzo."""
    H_, W_ = lienzo.shape[:2]
    ih, iw = img.shape[:2]
    x0, y0 = int(round(x)), int(round(y))
    cx0, cy0 = max(0, x0), max(0, y0)
    x1, y1 = min(W_, x0 + iw), min(H_, y0 + ih)
    if x1 <= cx0 or y1 <= cy0:
        return
    src = img[cy0 - y0:y1 - y0, cx0 - x0:x1 - x0]
    a = src[:, :, 3:4] * alfa
    rgb = src[:, :, :3] * (alfa if premult else a)
    z = lienzo[cy0:y1, cx0:x1]
    z[:, :, :3] = rgb + z[:, :, :3] * (1 - a)
    z[:, :, 3:4] = a + z[:, :, 3:4] * (1 - a)


def _barra(lienzo, x0, y0, x1, y1, rgb=(1, 1, 1), alfa=1.0):
    # rectángulo lleno (líneas del eje, marcas); rgb en orden R, G, B
    H_, W_ = lienzo.shape[:2]
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(W_, int(x1)), min(H_, int(y1))
    if x1 > x0 and y1 > y0:
        z = lienzo[y0:y1, x0:x1]
        z[:, :, 0], z[:, :, 1], z[:, :, 2] = (rgb[2] * alfa + z[:, :, 0] * (1 - alfa),
                                              rgb[1] * alfa + z[:, :, 1] * (1 - alfa),
                                              rgb[0] * alfa + z[:, :, 2] * (1 - alfa))
        z[:, :, 3] = alfa + z[:, :, 3] * (1 - alfa)


def _texto(txt, tam, rgb=(1, 1, 1)):
    """Texto con la tipografía del proyecto (lo dibuja text_render de Touch)."""
    np = _np()
    t = C.op('text_render')
    t.par.text = txt
    t.par.fontfile = FUENTE_GRILLA
    t.par.fontsizex = tam
    t.par.fontcolorr, t.par.fontcolorg, t.par.fontcolorb = rgb
    t.par.resolutionw = int(len(txt) * tam * 0.75 + tam * 2)
    t.par.resolutionh = int(tam * 1.8)
    t.cook(force=True)
    a = np.flipud(t.numpyArray(delayed=False)).astype(np.float32)[:, :, [2, 1, 0, 3]]
    cols = np.where(a[:, :, 3].max(axis=0) > 0.01)[0]
    return a[:, cols[0]:cols[-1] + 1].copy() if len(cols) else a      # premultiplicado


def _pastilla(lienzo, txt, cx, y, rgb=CIAN, alfa=0.9):
    # texto blanco sobre una pastilla de color (se lee bien sobre el fondo claro)
    th, tw = txt.shape[:2]
    pad = 0.45 * th
    x0, x1 = cx - tw / 2 - pad, cx + tw / 2 + pad
    _barra(lienzo, x0, y, x1, y + th, rgb, alfa)
    _pegar(lienzo, txt, cx - tw / 2, y, premult=True)
    return x0, x1


def _miniatura(p, w, h):
    import cv2
    reg = P.op('script_registro').module
    img = cv2.imread(reg.ruta('miniaturas', p.get('captura', '')), cv2.IMREAD_UNCHANGED)
    if img is None or img.ndim < 3 or img.shape[2] < 4:
        return None
    return cv2.resize(img, (max(1, int(w)), max(1, int(h))),
                      interpolation=cv2.INTER_AREA).astype('float32') / 255


def _guardar(lienzo, archivo):
    import cv2
    np = _np()
    alfa = lienzo[:, :, 3:4]
    rgb = np.where(alfa > 0, lienzo[:, :, :3] / np.maximum(alfa, 1e-6), 0)
    cv2.imwrite(archivo, (np.concatenate([rgb, alfa], axis=2) * 255).clip(0, 255).astype(np.uint8))


# ---------- Tipo 'filtro' / 'todas': mosaico (las recientes grandes y cerca) ----------
def _viz_mosaico(personas, aw, ah):
    lienzo = _lienzo(aw, ah)
    if not personas:
        return lienzo
    reg = P.op('script_registro').module
    asp = reg.MINIATURA[0] / reg.MINIATURA[1]
    lugares, i = [], 0
    for x, cant, h, w in _columnas(len(personas), aw, ah, asp):
        usados = min(cant, len(personas) - i)
        y0 = (ah - usados * h) / 2                  # columna incompleta: centrada
        for j in range(usados):
            lugares.append((personas[i], x, y0 + j * h, w, h))
            i += 1
    for p, x, y, w, h in reversed(lugares):         # las recientes quedan encima
        img = _miniatura(p, w, h)
        if img is not None:
            _pegar(lienzo, img, x, y)
    return lienzo


# ---------- Tipo 'grupos': dos grupos lado a lado con su porcentaje ----------
def _viz_grupos(otros, actual, cat, aw, ah):
    lienzo = _lienzo(aw, ah)
    total = len(otros) + 1                          # incluye a la persona que jugó
    grupos = GRUPOS[cat]
    k = len(grupos)                                 # 2 o 3 grupos lado a lado
    sep = 0.04 * aw
    mw = (aw - sep * (k - 1)) / k
    cab = 0.17 * ah                                 # alto del encabezado de cada grupo
    for j in range(1, k):                           # líneas que separan los grupos
        xl = j * (mw + sep) - sep / 2
        _barra(lienzo, xl - 1, 0.05 * ah, xl + 1, 0.95 * ah, (1, 1, 1), 0.5)
    for j, (valor, etiqueta) in enumerate(grupos):
        mio = str(actual.get(cat)) == valor
        grupo = [p for p in otros if p.get(cat) == valor]
        n = len(grupo) + (1 if mio else 0)
        x0 = j * (mw + sep)
        tam = 0.07 * ah
        while True:                                 # se achica si no cabe en su mitad
            txt = _texto('%s · %d%%' % (etiqueta, round(100 * n / total)), tam)
            if txt.shape[1] <= mw * 0.8 or tam < 12:
                break
            tam *= 0.9
        # tu grupo: pastilla celeste · el otro: pastilla gris clara
        _pastilla(lienzo, txt, x0 + mw / 2, 0.02 * ah,
                  CIAN if mio else (0.55, 0.62, 0.66), 0.95 if mio else 0.7)
        _pegar(lienzo, _viz_mosaico(grupo, mw, ah - cab), x0, cab, premult=True)
    return lienzo


# ---------- Tipo 'ranking': todas en un eje 0-100 según el puntaje del juego ----------
def _viz_ranking(otros, actual, aw, ah):
    reg = P.op('script_registro').module
    asp = reg.MINIATURA[0] / reg.MINIATURA[1]
    lienzo = _lienzo(aw, ah)
    izq, der, eje = 0.05 * aw, 0.05 * aw, 0.78 * ah

    def xs(v):
        return izq + (aw - izq - der) * max(0.0, min(100.0, v)) / 100

    def val(p):
        try:
            return float(p.get('puntaje_juego') or 0)
        except ValueError:
            return 0.0
    datos = sorted(otros, key=val)
    th = 0.40 * ah
    while True:                                     # achica las figuras hasta que entren
        w, niveles, lugares, cabe = th * asp, [], [], True
        for p in datos:
            cx = xs(val(p))
            l = 0
            while l < len(niveles) and any(abs(cx - o) < w * 0.7 for o in niveles[l]):
                l += 1
            if l == len(niveles):
                niveles.append([])
            niveles[l].append(cx)
            y = eje - th - l * th * 0.72
            if y < 0:
                cabe = False
                break
            lugares.append((p, cx - w / 2, y, w, th, l))
        if cabe or th < 24:
            break
        th *= 0.85
    for p, x, y, w, h, l in sorted(lugares, key=lambda t: -t[5]):   # las de abajo quedan encima
        img = _miniatura(p, w, h)
        if img is not None:
            _pegar(lienzo, img, x, y)
    # eje, marcas y números
    _barra(lienzo, izq, eje, aw - der, eje + 4, (1, 1, 1))
    for v in (0, 25, 50, 75, 100):
        x = xs(v)
        _barra(lienzo, x - 2, eje, x + 2, eje + 0.03 * ah, (1, 1, 1))
        t = _texto(str(v), 0.05 * ah)
        _pegar(lienzo, t, x - t.shape[1] / 2, eje + 0.035 * ah, premult=True)
    # dónde quedaste tú
    tu = val(actual)
    x = xs(tu)
    _barra(lienzo, x - 4, eje - 0.06 * ah, x + 4, eje + 0.11 * ah, CIAN)
    t = _texto('Tú · %d' % round(tu), 0.06 * ah)
    cx = min(max(t.shape[1] * 0.75, x), aw - t.shape[1] * 0.75)
    _pastilla(lienzo, t, cx, eje + 0.11 * ah)
    return lienzo


def _titulo_grilla(tipo, cat, actual, otros, n_filtro):
    if tipo == 'grupos':
        return TITULO_GRUPOS[cat].format(n=len(otros) + 1)
    if tipo == 'filtro':
        return TITULO_FILTRO[cat][str(actual.get(cat))].format(n=n_filtro)
    if tipo == 'ranking':
        return TITULO_RANKING.format(n=len(otros) + 1)
    return TITULO_TODAS.format(n=len(otros) + 1)


def construir_grillas(actual):
    """actual: fila del CSV de la persona que acaba de jugar (id, cabeza, color, pose, puntaje_juego)."""
    import glob
    import os
    reg = P.op('script_registro').module
    otros = [p for p in reg.leer() if p.get('id') != str(actual['id'])]
    otros.reverse()                                     # más reciente primero
    k = _k()
    aw, ah = GRILLA_AREA[2] * k * GRILLA_RES, GRILLA_AREA[3] * k * GRILLA_RES
    for viejo in glob.glob(reg.ruta('grillas', 'grilla_*.png')):
        try:
            os.remove(viejo)
        except OSError:
            pass
    titulos = []
    for i, (tipo, cat) in enumerate(PANTALLAS_GRILLA):
        n_filtro = 0
        if tipo == 'grupos':
            lienzo = _viz_grupos(otros, actual, cat, aw, ah)
        elif tipo == 'ranking':
            lienzo = _viz_ranking(otros, actual, aw, ah)
        elif tipo == 'filtro':
            grupo = [p for p in otros if p.get(cat) == str(actual.get(cat))]
            n_filtro = len(grupo)
            lienzo = _viz_mosaico(grupo, aw, ah)
        else:
            lienzo = _viz_mosaico(otros, aw, ah)
        titulos.append(_titulo_grilla(tipo, cat, actual, otros, n_filtro))
        archivo = reg.ruta('grillas', 'grilla_%d_%s.png' % (i + 1, actual['id']))
        _guardar(lienzo, archivo)
        # ruta relativa al proyecto: así funciona en cualquier computador
        C.op('moviefilein_grilla%d' % (i + 1)).par.file = os.path.relpath(archivo, project.folder).replace('\\', '/')
    C.store('titulos_grilla', titulos)
