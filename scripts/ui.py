# ============================================================
#  UI DE LA FRANJA (reemplaza los videos 1.MenuInicio, 3.Fase1, 6.Fase2)
# ============================================================
# Dibuja en Touch, a la resolución exacta de la franja:
#   - Idle: "Ritmo Corporal" + "Aprieta cualquier botón..." parpadeando
#   - Fase: barra grande "FASE 1 / Hábitos de salud" que entra y se va,
#           y después la barra chica + panel
#   - Panel: barra chica arriba ("Fase 1") + panel redondeado con texto y
#            según el modo: Sí/No, 4 botones, o barra de puntaje
#
# La usa flujo:
#   mostrar_idle()
#   mostrar_fase(titulo, subtitulo, header, texto, modo)
#   mostrar_panel(header, texto, modo, progreso=0, color=None)
#   modos: 'texto' | 'sino' | 'botones4' | 'barra'
#
# CAMBIAR ESTILO: colores y tamaños en ESTILO / TIEMPOS (abajo).
# Si cambias 'table_medidas' (resolución o franja), llama layout().
# ============================================================
import math

C = me.parent()      # el COMP ui
P = parent.Project   # /project1

# ---------- Estilo ----------
CIAN = (0.33, 0.85, 0.93)        # celeste de las barras y el panel
CLARO = (0.88, 0.97, 0.99)       # extremo claro del degradado
BOTON = (0.86, 0.95, 0.97)       # relleno de los botones dibujados
BOTON_BORDE = (0.30, 0.36, 0.40)

# Tamaños relativos al alto de la franja (H) o al alto del panel (ph)
TITULO_ALTO = 0.42      # barra grande (fracción de H)
HEADER_ALTO = 0.085     # barra chica de arriba (fracción de H)
PANEL_MARGEN = 0.05     # aire alrededor del panel (fracción de H)
PANEL_ANCHO = 0.86      # ancho del panel (fracción del ancho total)
IDLE_TITULO = 0.072     # "Ritmo Corporal" (fracción del ancho)
IDLE_SUBTITULO = 0.028  # "Aprieta cualquier botón..." (fracción del ancho)

# ---------- Tiempos (segundos) ----------
# Copiados de los videos: entra la barra, aparece el título, se va,
# y luego aparece el panel.
T_WIPE = (0.0, 0.7)          # la barra grande se despliega de izq. a der.
T_TITULO_IN = (0.5, 1.2)     # aparece "FASE 1"
T_TITULO_OUT = (3.0, 3.6)    # se va la barra grande
T_PANEL_IN_FASE = (4.0, 4.8) # aparece barra chica + panel
T_PANEL_IN = (0.0, 0.4)      # cuando se muestra el panel directo
T_IDLE_IN = (0.0, 1.5)
T_IDLE_SUB_IN = (1.5, 2.5)
T_BARRA = (0.4, 1.6)         # la barra de puntaje se llena


# ============================================================
#  Medidas
# ============================================================
def W():
    return int(P.op('table_medidas')['ancho_px', 1])


def H():
    return int(P.op('table_medidas')['banda_px', 1])


def _geo():
    w, h = W(), H()
    hh = round(HEADER_ALTO * h)
    m = round(PANEL_MARGEN * h)
    ph = h - hh - 2 * m
    pw = round(min(PANEL_ANCHO * w, 2.2 * ph))   # panel ancho: el texto queda en pocas líneas
    pcy = -hh / 2                       # centro del panel (origen al centro)
    return dict(w=w, h=h, hh=hh, ph=ph, pw=pw, pcy=pcy, ht=round(TITULO_ALTO * h))


# ============================================================
#  Animación (la leen las expresiones de los operadores)
# ============================================================
def _s(t, ab):
    a, b = ab
    x = 1.0 if b <= a else min(max((t - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)          # suavizado


def _t():
    return C.op('null_reloj')['timer_seconds'].eval()


def _cfg(nombre):
    return C.op('constant_cfg')[nombre].eval()


def wipe():
    return _s(_t(), T_WIPE) if _cfg('modo') == 1 else 0.0


def a_titulo():
    if _cfg('modo') != 1:
        return 0.0
    t = _t()
    return _s(t, (0.0, 0.3)) * (1 - _s(t, T_TITULO_OUT))


def a_titulo_txt():
    if _cfg('modo') != 1:
        return 0.0
    t = _t()
    return _s(t, T_TITULO_IN) * (1 - _s(t, T_TITULO_OUT))


def a_panel():
    m = _cfg('modo')
    if m == 1:
        return _s(_t(), T_PANEL_IN_FASE)
    if m == 2:
        return _s(_t(), T_PANEL_IN)
    return 0.0


def a_idle():
    return _s(_t(), T_IDLE_IN) if _cfg('modo') == 0 else 0.0


def a_idle_sub():
    if _cfg('modo') != 0:
        return 0.0
    pulso = C.op('lfo_pulso')[0].eval()     # solo se lee en idle
    return _s(_t(), T_IDLE_SUB_IN) * (0.55 + 0.45 * pulso)


# ---------- Manitos (instrucciones de la Fase 2, modo 'botones4') ----------
# Igual que el video 6.Fase2: en cada ronda se encienden 1 o 2 botones y una
# manito los "aprieta". Botones: 1 arriba-izq · 2 arriba-der · 3 abajo-izq · 4 abajo-der
MANO_RONDA = 0.8                      # segundos por ronda
MANO_PATRON = ((2,), (3,), (), (1, 4), (1, 2), (2,), (3,), (), (4,), (1, 3))
MANO_ALTO = 2.2                       # alto de la mano (en radios del botón)
MANO_DESFASE = (-0.25, -0.40)         # dónde queda la mano respecto al botón (en radios)


def _ronda():
    t = _t()
    return MANO_PATRON[int(t / MANO_RONDA) % len(MANO_PATRON)], (t % MANO_RONDA) / MANO_RONDA


def encendido(i):
    # 1 si el botón i está "encendido" en esta ronda (solo en el panel de 4 botones)
    if _cfg('b4') < 0.5:
        return 0.0
    patron, _ = _ronda()
    return 1.0 if i in patron else 0.0


def mano(i):
    # opacidad de la manito i: aparece, aprieta y se va dentro de la ronda
    if encendido(i) < 0.5:
        return 0.0
    _, f = _ronda()
    return _s(f, (0.05, 0.25)) * (1 - _s(f, (0.8, 0.98))) * a_panel()


def mano_escala(i):
    # pequeño "apretón": la mano se achica un poco a mitad de la ronda
    _, f = _ronda()
    return 1 - 0.08 * math.sin(math.pi * min(max((f - 0.25) / 0.5, 0.0), 1.0))


def progreso():
    if _cfg('barra') < 0.5:
        return 0.0
    return _cfg('progreso') * _s(_t(), T_BARRA)


# ============================================================
#  API para flujo
# ============================================================
def _set_cfg(**kw):
    c = C.op('constant_cfg')
    for k, v in kw.items():
        for i in range(8):
            p = getattr(c.par, 'const%dname' % i, None)
            if p is not None and p.eval() == k:
                getattr(c.par, 'const%dvalue' % i).val = v
                break


def _reiniciar_reloj():
    C.op('timer_reloj').par.start.pulse()


def _textos(header=None, texto=None, titulo=None, subtitulo=None):
    if header is not None:
        C.op('text_header').par.text = header
    if texto is not None:
        C.op('text_panel').par.text = texto
    if titulo is not None:
        C.op('text_fase').par.text = titulo
    if subtitulo is not None:
        C.op('text_subtitulo').par.text = subtitulo


def _modo_panel(modo, progreso=0, color=None):
    _set_cfg(sino=1 if modo == 'sino' else 0,
             b4=1 if modo == 'botones4' else 0,
             barra=1 if modo == 'barra' else 0,
             progreso=progreso)
    _posicionar_botones(modo)
    if color is not None:
        r = C.op('rectangle_barra_relleno')
        r.par.fillcolorr, r.par.fillcolorg, r.par.fillcolorb = color


def mostrar_idle():
    layout()
    _set_cfg(modo=0)
    _modo_panel('texto')
    _reiniciar_reloj()


def mostrar_fase(titulo, subtitulo, header, texto, modo='texto'):
    _textos(header, texto, titulo, subtitulo)
    _set_cfg(modo=1)
    _modo_panel(modo)
    _reiniciar_reloj()


def mostrar_panel(header, texto, modo='texto', progreso=0, color=None,
                  animar=True):
    _textos(header, texto)
    _set_cfg(modo=2)
    _modo_panel(modo, progreso, color)
    if animar:
        _reiniciar_reloj()


def cambiar_texto(texto):
    # Para la encuesta: cambia la pregunta sin repetir la animación
    _textos(texto=texto)


# ============================================================
#  Layout (posiciones en píxeles; origen al centro de la franja)
# ============================================================
def _posicionar_botones(modo):
    g = _geo()
    pw, ph, pcy = g['pw'], g['ph'], g['pcy']
    if modo == 'botones4':
        r = 0.1 * ph
        pos = [(-0.13 * pw, pcy - 0.06 * ph), (0.13 * pw, pcy - 0.06 * ph),
               (-0.13 * pw, pcy - 0.32 * ph), (0.13 * pw, pcy - 0.32 * ph)]
    else:  # sino
        r = 0.1 * ph
        pos = [(-0.25 * pw, pcy - 0.33 * ph), (0.25 * pw, pcy - 0.33 * ph),
               (0, 0), (0, 0)]
    for i, (x, y) in enumerate(pos):
        b = C.op('circle_boton%d' % (i + 1))
        b.par.centerx, b.par.centery = x, y
        b.par.radiusx = b.par.radiusy = r
        b.par.borderwidth = max(2, 0.18 * r)
        # manito sobre el botón (solo se ve en el panel de 4 botones)
        t = C.op('transform_mano%d' % (i + 1))
        if t is not None:
            w, h = g['w'], g['h']
            src = C.op('moviefilein_mano')
            asp = src.width / max(src.height, 1)
            alto = MANO_ALTO * r
            t.par.tx = (x + MANO_DESFASE[0] * r) / w
            t.par.ty = (y + MANO_DESFASE[1] * r) / h
            t.par.sx.expr = "%f * op('script_ui').module.mano_escala(%d)" % (alto * asp / w, i + 1)
            t.par.sy.expr = "%f * op('script_ui').module.mano_escala(%d)" % (alto / h, i + 1)


def layout():
    g = _geo()
    w, h, hh, ph, pw, pcy, ht = (g[k] for k in ('w', 'h', 'hh', 'ph', 'pw', 'pcy', 'ht'))

    # Resolución de todos los generadores
    for o in C.findChildren(depth=1):
        if o.family == 'TOP' and hasattr(o.par, 'outputresolution') \
                and o.name not in ('composite_salida',) and not o.inputs:
            o.par.outputresolution = 'custom'
            o.par.resolutionw, o.par.resolutionh = w, h

    # Barra grande (título)
    m = C.op('rectangle_mask_titulo')
    m.par.sizey = ht
    m.par.sizex.expr = "%d * op('script_ui').module.wipe()" % w
    m.par.centerx.expr = "-%f + %d * op('script_ui').module.wipe() / 2" % (w / 2, w)
    l = C.op('rectangle_linea_titulo')
    l.par.sizey = max(2, round(0.02 * h))
    l.par.centery = -ht / 2
    l.par.sizex.expr = m.par.sizex.expr
    l.par.centerx.expr = m.par.centerx.expr
    f = C.op('text_fase')
    f.par.fontsizex = round(0.42 * ht)
    f.par.positiony = round(0.08 * ht)
    s = C.op('text_subtitulo')
    s.par.fontsizex = round(0.12 * ht)
    s.par.positiony = round(-0.30 * ht)

    # Barra chica (header)
    mh = C.op('rectangle_mask_header')
    mh.par.sizex, mh.par.sizey = w, hh
    mh.par.centery = h / 2 - hh / 2
    th = C.op('text_header')
    th.par.fontsizex = round(0.6 * hh)
    th.par.positiony = round(h / 2 - hh / 2)

    # Panel
    mp = C.op('rectangle_mask_panel')
    mp.par.sizex, mp.par.sizey = pw, ph
    mp.par.centery = pcy
    mp.par.cornerradius = round(0.07 * ph)
    bp = C.op('rectangle_borde_panel')
    bp.par.sizex, bp.par.sizey = pw, ph
    bp.par.centery = pcy
    bp.par.cornerradius = round(0.07 * ph)
    bp.par.borderwidth = max(2, round(0.008 * ph))
    tp = C.op('text_panel')
    tp.par.fontsizex = round(0.062 * ph)
    tp.par.borderspace1 = round((w - pw) / 2 + 0.035 * pw)
    tp.par.borderspace2 = 0
    # con alineación arriba, positiony mide desde el borde superior (negativo = baja)
    tp.par.positiony = -round(h / 2 - (pcy + ph / 2) + 0.05 * ph)

    # Sí / No (etiquetas sobre los botones)
    for nombre, sx in (('text_si', -1), ('text_no', 1)):
        t = C.op(nombre)
        t.par.fontsizex = round(0.085 * ph)
        t.par.positionx = round(sx * 0.25 * pw)
        t.par.positiony = round(pcy - 0.13 * ph)

    # Barra de puntaje
    bm = C.op('rectangle_barra_marco')
    bm.par.sizex, bm.par.sizey = round(0.75 * pw), round(0.09 * ph)
    bm.par.centery = round(pcy - 0.25 * ph)
    bm.par.cornerradius = round(0.045 * ph)
    bm.par.borderwidth = max(2, round(0.01 * ph))
    br = C.op('rectangle_barra_relleno')
    bw = 0.75 * pw
    br.par.sizey = round(0.09 * ph)
    br.par.centery = bm.par.centery
    br.par.cornerradius = round(0.045 * ph)
    br.par.sizex.expr = "%f * op('script_ui').module.progreso()" % bw
    br.par.centerx.expr = "-%f + %f * op('script_ui').module.progreso() / 2" % (bw / 2, bw)

    # Idle
    it = C.op('text_idle_titulo')
    it.par.fontsizex = round(IDLE_TITULO * w)
    it.par.positiony = round(0.07 * h)
    isub = C.op('text_idle_subtitulo')
    isub.par.fontsizex = round(IDLE_SUBTITULO * w)
    isub.par.positiony = round(-0.12 * h)

    _posicionar_botones('sino')
