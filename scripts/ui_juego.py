# ============================================================
#  INTERFAZ DEL JUEGO DE RITMO (reemplaza JuegoCuadrado/Triangulo.png)
# ============================================================
# Misma composición que la imagen original (2560 x 1440), redibujada
# a la resolución de la franja:
#   izquierda : SCORE (número en vivo) · columna de energía (Assets-01/11)
#               que se llena y va mostrando las insignias de pose ·
#               ENCUESTA + esfera del color
#   centro    : figura 3D (escena4_ritmo), cambia de pose con el score
#   derecha   : Frecuencia cardiaca (corazón que late con el pulso)
#               Disposición al ejercicio (triángulo o cuadrado)
#
# Secuencia al empezar (preparar):
#   corazón en el pecho -> viaja al cuadro de frecuencia ->
#   "Prepárate" -> 3, 2, 1 -> "¡Ya!" (flujo inicia el juego)
#
# La usa flujo:
#   preparar(cubo, nivel_encuesta)  cubo: True/False (pregunta 9)
#                                   nivel_encuesta: 0 bajo, 1 medio, 2 alto
#   DURACION_PREP                   segundos hasta "¡Ya!"
#   set_puntaje(p)                  0 a 100
#   latido(bpm)
#
# CAMBIAR POSICIONES: ELEMENTOS (coordenadas de la imagen original,
# en píxeles de 2560x1440). Si cambias 'table_medidas', llama layout().
# ============================================================

import math

C = me.parent()
P = parent.Project
IMG = 'assets/imagenes/'

# nombre: (archivo, centro_x, centro_y, ancho) en coords de la imagen original
ELEMENTOS = {
    'score':      ('Assets-05.png', 293, 295, 270),
    'encuesta':   ('Assets-06.png', 293, 1087, 270),
    'esfera':     ('AssetsVerde.png', 293, 1205, 105),   # justo debajo de "ENCUESTA"
    'columna':    ('Assets-11.png', 287, 680, 298),
    'frec':       ('Assets-16.png', 2260, 296, 310),
    'frec_box':   ('Assets-18.png', 2260, 535, 300),
    'disp':       ('Assets-17.png', 2260, 806, 310),
    'disp_box':   ('Assets-15.png', 2260, 1020, 300),
    'pose1':      ('cubo_1.png', 293, 872, 200),   # abajo  = puntaje bajo
    'pose2':      ('cubo_2.png', 293, 674, 200),
    'pose3':      ('cubo_3.png', 293, 482, 200),   # arriba = puntaje alto
}
# Cuerpo de la columna (donde sube la energía): centro x, centro y, ancho, alto
COLUMNA_CUERPO = (293, 680, 205, 596)
# Qué tan llena está la columna (0-1) para cada score: así cada insignia
# aparece justo cuando cambia la pose (34 y 67)
RELLENO = ((0, 0.20), (34, 0.53), (67, 0.85), (100, 1.0))
UMBRALES_POSE = (34, 67)              # 0-33 pose 1 · 34-66 pose 2 · 67-100 pose 3
# Figura: se mide el cuerpo dentro del render para encuadrarlo exacto
FIGURA_ALTO = 0.80          # en el juego, el cuerpo (pose más alta) ocupa este alto de la zona
FIGURA_BAJAR = 0.07         # baja la figura (fracción del alto) para dejar espacio al tiempo
# ---------- Tiempo restante (bloque celeste sobre la figura) ----------
DURACION_JUEGO = 60         # segundos del juego (los define el Arduino: DURACION_SEG)
TIEMPO_CAJA = (0, 293, 210, 58)   # x, y (px desde el centro de la zona 1280x682), ancho, alto
TIEMPO_LETRA = 40
TIEMPO_COLOR = (0.33, 0.85, 0.93) # celeste de la interfaz
FIGURA_ZOOM_INICIO = 1.5    # antes de empezar se ve así de más grande (zoom)
FIGURA_FOCO_INICIO = 0.28   # en el zoom, qué altura del cuerpo queda al centro (0 = cabeza)
SCORE_TXT = (352, 297, 30)            # x, y, tamaño (igual que "SCORE:")
CORAZON_CAJA = (2260, 535, 170)       # dónde termina el corazón y su tamaño
CORAZON_PECHO = (0.5, 0.35, 0.05)     # y (desde la cabeza, 0-1 del cuerpo) y tamaño; la x se mide sola: centro del torso
CUENTA_TXT = (1280, 760, 110)
CIRCULO = (1280, 760, 330)            # círculo blanco de la cuenta: x, y, diámetro
CENTRO_Y = 720              # centro vertical de la imagen original (1440 / 2)
CONTENIDO = (2560, 1440)    # se usa la imagen completa (16:9 ~ zona de 122x65 cm)

ESFERAS = ('AssetsRojo.png', 'AssetsAmarillo-05.png', 'AssetsVerde.png')
COLORES = ('constant_color_bajo', 'constant_color_medio', 'constant_color_alto')   # en escena3_puntaje

# ---------- Secuencia "preparar" (segundos) ----------
T_VIAJE = (0.8, 2.2)        # el corazón va del pecho (figura grande) al cuadro
T_ACHICAR = (2.4, 3.2)      # la figura se achica a su tamaño de juego
CUENTA = ((2.4, 'Prepárate'), (3.6, '3'), (4.6, '2'), (5.6, '1'), (6.6, '¡Ya!'),
          (7.3, ''))
T_CIRCULO = ((3.4, 3.7), (7.0, 7.4))   # el círculo blanco aparece / se va
DURACION_PREP = 6.6         # en "¡Ya!" flujo inicia el juego en el Arduino


def W():
    return int(P.op('table_medidas')['ancho_px', 1])


def H():
    return int(P.op('table_medidas')['banda_px', 1])


def _escala():
    return min(W() / CONTENIDO[0], H() / CONTENIDO[1])


def _px(ix, iy):
    s = _escala()
    return (ix - 1280) * s, (CENTRO_Y - iy) * s


def _s(t, ab):
    a, b = ab
    x = min(max((t - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def _t():
    return C.op('null_reloj')['timer_seconds'].eval()


# ============================================================
#  Animación (la leen las expresiones)
# ============================================================
def relleno():
    p = C.op('null_vivo')['puntaje'].eval()
    for (p0, f0), (p1, f1) in zip(RELLENO, RELLENO[1:]):
        if p <= p1:
            return f0 + (f1 - f0) * (p - p0) / (p1 - p0)
    return 1.0


def a_pose(i):
    # La insignia i aparece cuando la energía pasa por ella
    f = relleno()
    umbral = RELLENO[i - 1][1]
    return min(max((f - umbral + 0.06) / 0.06, 0.0), 1.0)


def _corazon_pos():
    k = _s(_t(), T_VIAJE)
    (x0, y0, d0), (x1, y1, d1) = C.fetch('pecho', (0, 0, 10)), C.fetch('caja', (0, 0, 40))
    latido = C.op('null_vivo')['latido'].eval() if k >= 1 else 0
    d = (d0 + (d1 - d0) * k) * (1 + 0.25 * latido)
    return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, d


def corazon(par):
    x, y, d = _corazon_pos()
    w, h = W(), H()
    return {'tx': x / w, 'ty': y / h, 'sx': d / w, 'sy': d / h}[par]


def RES():
    return P.op('base_ui_resultados/script_ui').module


def _fase():
    return C.op('constant_vivo')['fase'].eval()


def figura_img():
    # (x, y, alto) de la imagen de la figura, en px de la franja
    asp = C.fetch('fig_asp', 0.75)
    if _fase() == 1:
        cuerpo, my, mx = C.fetch('cuerpo'), C.fetch('medio_y'), C.fetch('medio_x')
        jx, jy, jh = C.fetch('fig_juego')
        juego = (jx + (mx - 0.5) * jh * asp, jy - (my - 0.5) * jh, cuerpo * jh)   # cuerpo
        bx, by, alto = RES().figura_estado(juego)
        hh = alto / cuerpo
        return bx - (mx - 0.5) * hh * asp, by + (my - 0.5) * hh, hh
    k = _s(_t(), T_ACHICAR)
    (x0, y0, h0), (x1, y1, h1) = C.fetch('fig_grande'), C.fetch('fig_juego')
    return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, h0 + (h1 - h0) * k


def _pecho(fig):
    x, y, hh = fig
    asp = C.fetch('fig_asp', 0.75)
    fx, fy = C.fetch('pecho_render', (0.56, 0.33))
    return x + (fx - 0.5) * hh * asp, y + (0.5 - fy) * hh, hh * C.fetch('cuerpo', 0.71)


def figura(par):
    asp = C.fetch('fig_asp', 0.75)
    x, y, hh = figura_img()
    # Se dibuja sobre TODA la proyección (no solo la franja), para que en el
    # zoom inicial las piernas sigan hacia abajo en vez de cortarse
    w, ht = W(), int(P.op('table_medidas')['alto_px', 1])
    y += ht / 2 - H() / 2          # la franja está arriba de la proyección
    return {'tx': x / w, 'ty': y / ht, 'sx': hh * asp / w, 'sy': hh / ht}[par]


def tiempo_txt():
    # cuenta regresiva del juego: parte cuando termina "¡Ya!" (DURACION_PREP)
    if _fase() == 1:
        return '0:00'
    resta = DURACION_JUEGO - max(0.0, _t() - DURACION_PREP)
    s = int(math.ceil(min(max(resta, 0.0), DURACION_JUEGO)))
    return '%d:%02d' % (s // 60, s % 60)


def a_circulo():
    if _fase() == 1:
        return 0.0
    t = _t()
    return _s(t, T_CIRCULO[0]) * (1 - _s(t, T_CIRCULO[1]))


def a_interfaz():
    return 1 - _s(RES().t(), RES().T_SALE_INTERFAZ) if _fase() == 1 else 1.0


def a_corazon():
    return 1 - _s(RES().t(), (0.0, 0.6)) if _fase() == 1 else 1.0


def a_simbolo():
    return _s(RES().t(), (0.3, 1.0)) if _fase() == 1 else 0.0


def simbolo(par):
    # en el cuadro -> vuelve al pecho -> sigue a la figura
    tt = RES().t()
    cx, cy, cd = C.fetch('caja', (0, 0, 40))
    pop = 1 + 0.25 * _s(tt, (0.3, 0.7)) - 0.25 * _s(tt, (0.7, 1.0))
    px_, py_, alto = _pecho(figura_img())
    pd = 0.09 * alto
    k = _s(tt, RES().T_AL_PECHO)
    x, y, d = cx + (px_ - cx) * k, cy + (py_ - cy) * k, (cd * pop) + (pd - cd * pop) * k
    w, h = W(), H()
    return {'tx': x / w, 'ty': y / h, 'sx': d / w, 'sy': d / h}[par]


def cuenta():
    if _fase() == 1:
        return ''
    t = _t()
    txt = ''
    for inicio, texto in CUENTA:
        if t >= inicio:
            txt = texto
    return txt


# ============================================================
#  API
# ============================================================
def _vivo(nombre, valor):
    v = C.op('constant_vivo')
    for i in range(6):
        p = getattr(v.par, 'const%dname' % i, None)
        if p is not None and p.eval() == nombre:
            getattr(v.par, 'const%dvalue' % i).val = valor
            return


def preparar(cubo, nivel_encuesta):
    nivel = max(0, min(2, int(nivel_encuesta)))
    forma = 'cubo' if cubo else 'cono'
    for i in (1, 2, 3):
        C.op('moviefilein_pose%d' % i).par.file = IMG + '%s_%d.png' % (forma, i)
    C.op('moviefilein_columna').par.file = IMG + ('Assets-11.png' if cubo else 'Assets-01.png')
    C.op('moviefilein_disp_box').par.file = IMG + ('Assets-15.png' if cubo else 'Assets-10.png')
    C.op('moviefilein_esfera').par.file = IMG + ESFERAS[nivel]
    # corazón del color de la encuesta (igual que la figura)
    c = P.op('container_color_encuesta/' + COLORES[nivel])
    rgb = (c.par.colorr.eval(), c.par.colorg.eval(), c.par.colorb.eval())
    m = P.op('container_figura/phong_corazon')
    m.par.diffr, m.par.diffg, m.par.diffb = rgb
    m.par.ambr, m.par.ambg, m.par.ambb = [v * 0.6 for v in rgb]
    m.par.emitr, m.par.emitg, m.par.emitb = [v * 0.25 for v in rgb]
    set_puntaje(0)
    _vivo('bpm', 0)
    _vivo('fase', 0)
    C.op('timer_reloj').par.start.pulse()


def resultados():
    # La secuencia la cronometra base_ui_resultados (mostrar())
    _vivo('fase', 1)


def set_puntaje(p):
    p = max(0, min(100, p))
    _vivo('puntaje', p)
    _vivo('nivel', 0 if p < UMBRALES_POSE[0] else (1 if p < UMBRALES_POSE[1] else 2))


def latido(bpm):
    _vivo('bpm', bpm)
    _vivo('latido', 1)
    run("op({!r}).module._vivo('latido', 0)".format(me.path), delayFrames=4)


# ============================================================
#  Layout
# ============================================================
def _colocar(t, ix, iy, ancho, aspecto):
    # transformTOP: la imagen ocupa toda la salida con s=1; se escala y mueve
    w, h, s = W(), H(), _escala()
    x, y = _px(ix, iy)
    t.par.sx = ancho * s / w
    t.par.sy = ancho * s / aspecto / h
    t.par.tx = x / w
    t.par.ty = y / h


def layout():
    w, h, s = W(), H(), _escala()
    for o in C.findChildren(depth=1):
        if o.family == 'TOP' and o.OPType in ('transformTOP', 'rectangleTOP', 'textTOP', 'circleTOP') \
                and o.name != 'transform_figura':
            o.par.outputresolution = 'custom'
            o.par.resolutionw, o.par.resolutionh = w, h
    for nombre, (archivo, ix, iy, ancho) in ELEMENTOS.items():
        src = C.op('moviefilein_' + nombre)
        src.cook(force=True)
        _colocar(C.op('transform_' + nombre), ix, iy, ancho, src.width / max(src.height, 1))

    # Energía dentro de la columna
    cx, cy, cw, ch = COLUMNA_CUERPO
    x, y = _px(cx, cy)
    en = C.op('rectangle_energia')
    base = y - ch * s / 2
    en.par.sizex = cw * s
    en.par.centerx = x
    en.par.cornerradius = cw * s / 2
    en.par.sizey.expr = "max(%f, %f * op('script_ui').module.relleno())" % (cw * s, ch * s)
    en.par.centery.expr = "%f + me.par.sizey / 2" % base

    # Figura 3D: se mide el cuerpo dentro del render (sin márgenes)
    src = C.op('select_figura')
    asp = src.width / max(src.height, 1)
    C.store('fig_asp', asp)
    a = src.numpyArray(delayed=False)[:, :, 3]
    filas = [i for i in range(a.shape[0]) if a[i].max() > 0.05]
    cols = [j for j in range(a.shape[1]) if a[:, j].max() > 0.05]
    if filas and cols:
        n = a.shape[0]
        arriba, abajo = 1 - (max(filas) + 1) / n, 1 - min(filas) / n   # 0 = borde de arriba
        izq, der = min(cols) / a.shape[1], (max(cols) + 1) / a.shape[1]
    else:
        arriba, abajo, izq, der = 0.1, 0.9, 0.3, 0.7
    # se encuadra con la pose más alta (brazos arriba) para que ninguna se corte
    alturas = P.op('container_figura/table_alto_figura')
    if alturas is not None and alturas.numRows > 1:
        y0s = [float(alturas[i, 'y0']) for i in range(1, alturas.numRows)]
        y1s = [float(alturas[i, 'y1']) for i in range(1, alturas.numRows)]
        cabeza = 1 - min(y1s)                 # punta de la cabeza (pose sin brazos arriba)
        arriba, abajo = min(arriba, 1 - max(y1s)), max(abajo, 1 - min(y0s))
    else:
        cabeza = arriba
    cuerpo = abajo - arriba
    medio_y, medio_x = (arriba + abajo) / 2, (izq + der) / 2
    # juego: cuerpo completo, centrado en la franja
    hh = FIGURA_ALTO * h / cuerpo
    juego = (-(medio_x - 0.5) * hh * asp, (medio_y - 0.5) * hh - FIGURA_BAJAR * h, hh)
    # inicio: zoom, con la parte alta del cuerpo al centro
    hh2 = hh * FIGURA_ZOOM_INICIO
    foco = arriba + FIGURA_FOCO_INICIO * cuerpo
    grande = (-(medio_x - 0.5) * hh2 * asp, (foco - 0.5) * hh2, hh2)
    C.store('fig_juego', juego)
    C.store('fig_grande', grande)
    px_, py_, pd = CORAZON_PECHO
    C.store('cuerpo', cuerpo)
    C.store('asp', asp)
    C.store('medio_y', medio_y)
    C.store('medio_x', medio_x)
    # centro del torso a la altura del pecho (sin contar los brazos): el tramo
    # más ancho de esa fila del render
    fy_pecho = cabeza + py_ * (abajo - cabeza)
    fila = a[min(a.shape[0] - 1, max(0, int((1 - fy_pecho) * a.shape[0])))] > 0.05
    tramos, ini = [], None
    for j, v in enumerate(list(fila) + [False]):
        if v and ini is None:
            ini = j
        elif not v and ini is not None:
            tramos.append((j - ini, ini, j))
            ini = None
    fx_pecho = ((max(tramos)[1] + max(tramos)[2]) / 2 / a.shape[1]) if tramos else izq + px_ * (der - izq)
    C.store('pecho_render', (fx_pecho, fy_pecho))
    fig = C.op('transform_figura')
    fig.par.outputresolution = 'custom'
    fig.par.resolutionw = w
    fig.par.resolutionh = int(P.op('table_medidas')['alto_px', 1])
    for p in ('tx', 'ty', 'sx', 'sy'):
        getattr(fig.par, p).expr = "op('script_ui').module.figura('%s')" % p

    # Corazón: del pecho de la figura grande al cuadro de frecuencia
    gx, gy, gh = grande
    px_, py_, pd = CORAZON_PECHO
    fx, fy = fx_pecho, fy_pecho             # en fracción del render (centro del pecho)
    pecho = (gx + (fx - 0.5) * gh * asp, gy + (0.5 - fy) * gh, pd * gh)
    bx, by, bd = CORAZON_CAJA
    cxp, cyp = _px(bx, by)
    C.store('pecho', pecho)
    C.store('caja', (cxp, cyp, bd * s))

    # Círculo blanco de la cuenta regresiva
    cx, cy, cd = CIRCULO
    x, y = _px(cx, cy)
    c = C.op('circle_cuenta')
    c.par.centerx, c.par.centery = x, y
    c.par.radiusx = c.par.radiusy = cd * s / 2

    # Tiempo restante: bloque celeste sobre la figura
    tx, ty, tw, th = TIEMPO_CAJA
    rt = C.op('rectangle_tiempo')
    if rt is not None:
        rt.par.centerx, rt.par.centery = tx, ty
        rt.par.sizex, rt.par.sizey = tw, th
        rt.par.cornerradius = th / 2
        rt.par.fillcolorr, rt.par.fillcolorg, rt.par.fillcolorb = TIEMPO_COLOR
        tt = C.op('text_tiempo')
        tt.par.positionx, tt.par.positiony = tx, ty
        tt.par.fontsizex = TIEMPO_LETRA

    # Textos
    for nombre, (ix, iy, tam) in (('text_score', SCORE_TXT), ('text_cuenta', CUENTA_TXT)):
        t = C.op(nombre)
        x, y = _px(ix, iy)
        t.par.positionx, t.par.positiony = x, y
        t.par.fontsizex = tam * s
