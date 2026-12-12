# ============================================================
#  FLUJO DE LA INSTALACIÓN (máquina de estados)
# ============================================================
# Entradas:
#   boton(n)   -> BTN,n del Arduino o teclas 1-4 (chopexec_teclado)
#   linea(txt) -> cada línea que manda el Arduino (serial1_callbacks)
# Salidas:
#   op('constant_escena')['escena'] -> switch1 (0 = ui de la franja, 1 = juego 3D)
#   ui (scripts/ui.py): idle, títulos de fase, paneles, mensajes
#   tabla_respuestas (1 = Sí, 0 = No)
#   '\n' al Arduino para iniciar (o cancelar) reposo y juego
#   leds -> lista de LEDs encendidos (para la simulación)
#
# Sin Arduino conectado, SIMULA sus mensajes para poder probar
# todo el recorrido con el teclado (teclas 1 = Sí, 2 = No).
# ============================================================

# ---------- Tiempos (segundos) ----------
SIN_PULSO_MAX_S = 15       # sin pulso -> "El sensor no registra datos" -> idle (solo si SENSOR_TOLERANTE = False)
# SENSOR TOLERANTE: el sensor se intenta leer de verdad, pero si no se lee
# la interacción NO se detiene: se sigue igual (el Arduino rellena con un
# pulso simulado) y si el tipo de corazón no sale claro, se elige al azar.
SENSOR_TOLERANTE = True
ESPERA_PULSO_S = 12        # con SENSOR_TOLERANTE: segundos esperando pulso antes de seguir igual
SENSOR_MIN_S = 12          # la pantalla "Pon el sensor en el lóbulo..." se ve al menos estos segundos
JUEGO_INACTIVO_MAX_S = 40  # sin tocar botones en el juego -> idle
CONFIRMAR_PULSO_S = 3      # "Midiendo pulso" antes de las instrucciones
PUNTAJE_S = 5              # pantalla de puntaje de la encuesta
LED_INICIO_S = 1           # al empezar: el botón tocado se enciende este rato
RESPUESTA_LED_S = 0.7      # encuesta: el LED del botón elegido queda encendido este rato antes de pasar a la siguiente pregunta
INTRO_JUEGO_S = 10         # título "FASE 2" + instrucciones antes de jugar
AVISO_S = 4
FIN_S = 5                  # placeholder hasta tener las visualizaciones
# Resultados: duraciones en base_ui_resultados/script_ui (DUR_FINALES, DUR_COMPARACION)

# ---------- Corazón: ¿la frecuencia subió de golpe o de a poco? ----------
# Se mira el BPM en vivo durante el juego: si llega al 80% de su subida
# antes de RAPIDO_S segundos -> 'repentino'; si no -> 'paulatino'.
RAPIDO_S = 15
SUBIDA_MIN_BPM = 10        # si sube menos que esto, se considera paulatino
NUM_PREGUNTAS = 9

# ---------- Textos ----------
HEADER_1 = 'Fase 1'
HEADER_2 = 'Fase 2'
# Texto en varias líneas: va entre paréntesis y cada línea entre comillas ('\n' = salto de línea)
TXT_SENSOR = ('Pon el sensor en el lóbulo de tu oreja para medir tu pulso.\n'
              'Si tienes aros, quítatelos para una mejor medición.\n'
              'No te lo saques hasta el final de la interacción.')
TXT_SIN_PULSO = 'El sensor no detecta pulsaciones'
TXT_MIDIENDO = 'Midiendo pulso...'
TXT_ERROR = 'El sensor no registra datos'
TXT_INSTR_1 = ('Contesta la siguiente encuesta sobre tus hábitos cotidianos '
               'para conocer tu nivel de salud y crear tu avatar. Para '
               'contestar las preguntas presiona los botones superiores.'
               '¿Estás listo?')
TXT_INSTR_2 = ('Presiona con tus manos la mayor cantidad de botones a medida '
               'que se vayan encendiendo.\n'
               'No te quites el sensor durante el juego.')
TITULO_1 = ('FASE 1', 'Hábitos de salud')
TITULO_2 = ('FASE 2', 'Control físico')
NIVELES_ENCUESTA = ('Nivel bajo', 'Nivel medio', 'Nivel alto')  # <=3, <=6, >6

# ---------- Estado -> entrada de switch1 ----------
JUEGO_3D = ('PREPARATE', 'JUEGO', 'RESULTADOS', 'FIN')   # se ven en ui_juego; el resto en ui

P = me.parent()


def UI():
    return P.op('base_ui/script_ui').module


def UI_JUEGO():
    return P.op('base_ui_juego/script_ui').module


def UI_RES():
    return P.op('base_ui_resultados/script_ui').module


def REG():
    return P.op('script_registro').module


def _puntaje_juego(a, e, o):
    # Igual que JuegoRitmo.h: (aciertos - errores) / objetivos, 0 a 100
    objetivos = a + o
    return round(100 * max(a - e, 0) / objetivos) if objetivos else 0


# LEDs que se encienden en todo el juego (aprox.): 5 rondas lentas de 1,6 s +
# rondas de 0,8 s hasta el minuto ≈ 70 rondas × 1,5 LEDs. Sirve para que el
# puntaje EN VIVO (y el llenado del cuerpo) empiece en 0 y suba de a poco.
OBJETIVOS_ESPERADOS = 70     # antes 105: ahora se llena ~1,5 veces más rápido


def _puntaje_en_vivo(a, e, o):
    # Igual que el puntaje final, pero dividido por todo lo que falta por jugar:
    # al principio un acierto suma poco; al final coincide con el puntaje real.
    objetivos = max(a + o, OBJETIVOS_ESPERADOS)
    return round(100 * max(a - e, 0) / objetivos)


def _contar(campo, n=1):
    c = _get('conteo', {'a': 0, 'e': 0, 'o': 0})
    c[campo] += n
    _set('conteo', c)
    UI_JUEGO().set_puntaje(_puntaje_en_vivo(c['a'], c['e'], c['o']))


# ============================================================
#  Utilidades
# ============================================================
def _get(k, d=None):
    return me.fetch(k, d)


def _set(k, v):
    me.store(k, v)


def estado():
    return _get('constant_escena', 'IDLE')


def _ir(nuevo):
    _set('constant_escena', nuevo)
    P.op('constant_escena').par.const0value = 1 if nuevo in JUEGO_3D else 0
    _musica(nuevo)
    debug('[Flujo] ->', nuevo)


# ---------- Música (assets/musica) ----------
# Feel_The_Heat: todo menos el juego. Break_the_Targets: Prepárate + juego.
# El fundido (1 s) está en lag_musica; los archivos en audiofilein_menu / audiofilein_juego.
MUSICA_JUEGO = ('PREPARATE', 'JUEGO')


def _musica(nuevo):
    c = P.op('constant_musica')
    juego = nuevo in MUSICA_JUEGO
    if juego and not c.par.const0value.eval():
        P.op('audiofilein_juego').par.cuepulse.pulse()   # el tema del juego parte desde el inicio
    c.par.const0value = 1 if juego else 0


def _despues(nombre, seg, funcion):
    # Timer cancelable: solo se ejecuta si nadie lo canceló/reprogramó
    tok = _get('tok_' + nombre, 0) + 1
    _set('tok_' + nombre, tok)
    run("op({!r}).module._disparar({!r}, {}, {!r})".format(
        me.path, nombre, tok, funcion), delayMilliSeconds=int(seg * 1000))


def _cancelar(*nombres):
    for n in nombres:
        _set('tok_' + n, _get('tok_' + n, 0) + 1)


def _disparar(nombre, tok, funcion):
    if _get('tok_' + nombre, 0) == tok:
        globals()[funcion]()


TIMERS = ('sin_pulso', 'confirmar', 'puntaje', 'intro', 'cuenta', 'inactivo',
          'aviso', 'fin', 'respuesta')


# ============================================================
#  Arduino
# ============================================================
def _conectado():
    s = P.op('serial_arduino')
    return s.par.active.eval() and not s.warnings()


def _fase():
    # espera_reposo | reposo | cerrando_reposo | espera_juego | juego | cerrando_juego
    return _get('fase', 'espera_reposo')


def _enviar_start():
    # El mismo '\n' INICIA si el Arduino está esperando
    # y CANCELA si está midiendo (vuelve a espera_reposo)
    if _conectado():
        P.op('serial_arduino').send('\n', terminator='')
    else:
        _sim_start()


def _led_arduino(n):
    # Encuesta: '1'..'4' enciende solo ese LED, '0' apaga todos (sin '\n', que es START)
    if _conectado():
        P.op('serial_arduino').send(str(n), terminator='')


# ============================================================
#  Entradas
# ============================================================
def boton(n):
    e = estado()
    if e == 'IDLE':
        _empezar()
        _led_arduino(n)                   # se enciende el botón con que se empezó
        _despues('led_inicio', LED_INICIO_S, '_apagar_led_inicio')
    elif e == 'INSTRUCCIONES' and n in (1, 2):
        _mostrar_pregunta(0, animar=True)
        _ir('ENCUESTA')
    elif e == 'ENCUESTA' and n in (1, 2):
        if _get('respondiendo'):
            return                        # ya eligió: espera a la siguiente pregunta
        _set('respondiendo', True)
        _set('respuesta', 1 if n == 1 else 0)
        _led_arduino(n)                   # se enciende el LED del botón elegido
        _despues('respuesta', RESPUESTA_LED_S, '_tras_respuesta')
    elif e == 'JUEGO' and not _conectado():
        # Simulación: el teclado hace de botón del juego
        r = 'ACIERTO' if n in _get('leds_on', []) else 'ERROR'
        linea('[Juego] Boton {}: {}'.format(n, r))


def linea(msg):
    m = msg.strip()
    if not m:
        return
    f = _fase()

    if m.startswith('BTN,'):
        try:
            boton(int(m.split(',')[1]))
        except ValueError:
            pass

    # --- Pulso ---
    elif 'latido' in m or 'Pulso detectado' in m or m.startswith('[Reposo] s='):
        _hay_pulso()
        if 'BPM:' in m and estado() in ('PREPARATE', 'JUEGO'):
            # "latido  BPM: 78" -> frecuencia cardiaca en la interfaz del juego
            try:
                bpm = int(m.split('BPM:')[1].split()[0])
                UI_JUEGO().latido(bpm)
                if estado() == 'JUEGO':
                    import time
                    muestras = _get('muestras_bpm', [])
                    muestras.append((time.time() - _get('t_juego', time.time()), bpm))
                    _set('muestras_bpm', muestras)
            except (ValueError, IndexError):
                pass
    elif 'Sin se' in m:  # ">> Sin señal (BPM = 0)..."
        _sin_pulso()

    # --- Fases del Arduino ---
    elif m.startswith('=== EstadoReposo'):
        _set('fase', 'reposo')
    elif m.startswith('=== Fin de EstadoReposo'):
        _set('fase', 'cerrando_reposo')
    elif f == 'cerrando_reposo' and m.startswith('BPMLimite'):
        _set('fase', 'espera_juego')
        if _get('abortar_al_terminar_reposo'):      # hubo reinicio manual
            _set('abortar_al_terminar_reposo', False)
            _abortar_espera_juego()
        else:
            _reposo_listo()
    elif 'Repite el reposo' in m:
        _set('fase', 'espera_reposo')
        if SENSOR_TOLERANTE:
            _enviar_start()               # se vuelve a medir el reposo sin cortar la encuesta
        else:
            _falla_sensor(cancelar_arduino=False)
    elif m.startswith('=== EstadoJuego'):
        _set('fase', 'juego')
    elif m.startswith('[Juego] Ronda') and 'botones:' in m:
        # "[Juego] Ronda 3 -> botones: 1 4"  -> brillan esos botones
        nums = [int(x) for x in m.split('botones:')[1].split() if x.isdigit()]
        _leds(nums)
    elif m.startswith('[Juego] Ronda') and 'omitidos=' in m:
        # "[Juego] Ronda 3: omitidos=1" -> cuenta para el score
        try:
            _contar('o', int(m.split('omitidos=')[1].split()[0]))
        except (ValueError, IndexError):
            pass
    elif m.startswith('[Juego] Boton'):
        # "[Juego] Boton 2: ACIERTO ..." -> ese LED se apagó
        _actividad_juego()
        if 'ACIERTO' in m:
            n = int(m.split()[2].rstrip(':'))
            _leds([b for b in _get('leds_on', []) if b != n])
            _contar('a')
        elif 'ERROR' in m:
            _contar('e')
    elif m.startswith('=== Fin de EstadoJuego'):
        _set('fase', 'cerrando_juego')
        _cancelar('inactivo')
        _leds([])
    elif m.startswith('DATA,'):
        _set('fase', 'espera_reposo')
        if estado() == 'JUEGO':                   # si hubo reinicio manual, se ignora
            _datos(m)
    elif ('Participante' in m or 'cancelada' in m
          or 'pulseSensor' in m):
        _set('fase', 'espera_reposo')


# ============================================================
#  Pasos del recorrido
# ============================================================
def _empezar():
    _limpiar_participante()
    _ir('SENSOR')
    UI().mostrar_panel(HEADER_1, TXT_SENSOR, 'texto')
    import time
    _set('t_sensor', time.time())         # para mostrar las instrucciones del sensor un mínimo
    _enviar_start()                       # inicia EstadoReposo
    if SENSOR_TOLERANTE:
        _despues('sin_pulso', ESPERA_PULSO_S, '_seguir_sin_pulso')
    else:
        _despues('sin_pulso', SIN_PULSO_MAX_S, '_falla_sensor')


def _seguir_sin_pulso():
    # SENSOR_TOLERANTE: no se leyó el pulso, pero la interacción sigue igual
    if estado() == 'SENSOR' and not _get('pulso_ok'):
        debug('[Flujo] Sin pulso: se sigue igual (sensor tolerante)')
        _set('pulso_ok', True)
        UI().cambiar_texto(TXT_MIDIENDO)
        _despues('confirmar', CONFIRMAR_PULSO_S, '_a_instrucciones')


def _hay_pulso():
    _cancelar('sin_pulso')
    if estado() == 'SENSOR' and not _get('pulso_ok'):
        # la pantalla "Pon el sensor..." se ve al menos SENSOR_MIN_S aunque el pulso llegue antes
        import time
        resta = SENSOR_MIN_S - (time.time() - _get('t_sensor', 0))
        if resta > 0:
            _despues('confirmar', resta, '_midiendo')
        else:
            _midiendo()
    _set('pulso_ok', True)


def _midiendo():
    if estado() == 'SENSOR':
        UI().cambiar_texto(TXT_MIDIENDO)
        _despues('confirmar', CONFIRMAR_PULSO_S, '_a_instrucciones')


def _sin_pulso():
    if _fase() not in ('reposo', 'juego'):
        return
    if SENSOR_TOLERANTE:
        return                            # se sigue igual: el Arduino rellena el pulso
    if estado() == 'SENSOR':
        _cancelar('confirmar')
        _set('pulso_ok', False)
        UI().cambiar_texto(TXT_SIN_PULSO)
    if _fase() == 'reposo':
        _despues('sin_pulso', SIN_PULSO_MAX_S, '_falla_sensor')


def _a_instrucciones():
    if estado() != 'SENSOR':
        return
    _ir('INSTRUCCIONES')
    # Se puede responder (Sí/No) aunque la animación no haya terminado
    UI().mostrar_fase(TITULO_1[0], TITULO_1[1], HEADER_1, TXT_INSTR_1, 'sino')


def _mostrar_pregunta(i, animar=False):
    P.op('constant_pregunta').par.const0value = i
    txt = P.op('table_preguntas')[i, 0].val.strip()
    header = '{} · Pregunta {} de {}'.format(HEADER_1, i + 1, NUM_PREGUNTAS)
    if animar:
        UI().mostrar_panel(header, txt, 'sino')
    else:
        P.op('base_ui/text_header').par.text = header
        UI().cambiar_texto(txt)


def _responder(valor):
    i = int(P.op('constant_pregunta').par.const0value)
    tabla = P.op('table_respuestas')
    if tabla.numRows <= i:
        tabla.setSize(i + 1, 1)
    tabla[i, 0] = valor
    if i + 1 < NUM_PREGUNTAS:
        _mostrar_pregunta(i + 1)
    else:
        _mostrar_puntaje()


def _apagar_led_inicio():
    if not _get('respondiendo'):
        _led_arduino(0)


def _tras_respuesta():
    _set('respondiendo', False)
    _led_arduino(0)                       # siguiente pregunta: LEDs apagados
    _responder(_get('respuesta', 0))


def _mostrar_puntaje():
    _ir('PUNTAJE')
    tabla = P.op('table_respuestas')
    total = sum(int(float(tabla[i, 0].val or 0)) for i in range(NUM_PREGUNTAS))
    nivel = 0 if total <= 3 else (1 if total <= 6 else 2)
    # mismos colores que usa la figura (escena3_puntaje/color_bajo|medio|alto)
    c = P.op('container_color_encuesta/' + ('constant_color_bajo', 'constant_color_medio', 'constant_color_alto')[nivel])
    color = (c.par.colorr.eval(), c.par.colorg.eval(), c.par.colorb.eval())
    texto = 'Tu puntaje: {} / {}\n{}'.format(total, NUM_PREGUNTAS, NIVELES_ENCUESTA[nivel])
    UI().mostrar_panel(HEADER_1, texto, 'barra', progreso=total / NUM_PREGUNTAS,
                       color=color)
    _despues('puntaje', PUNTAJE_S, '_tras_puntaje')


def _tras_puntaje():
    if _get('reposo_listo'):
        _a_intro_juego()
    else:
        _ir('MIDIENDO')
        UI().mostrar_panel(HEADER_1, TXT_MIDIENDO, 'texto')


def _reposo_listo():
    _set('reposo_listo', True)
    _cancelar('sin_pulso')
    if estado() == 'MIDIENDO':
        _a_intro_juego()


def _a_intro_juego():
    _ir('INTRO_JUEGO')
    UI().mostrar_fase(TITULO_2[0], TITULO_2[1], HEADER_2, TXT_INSTR_2, 'botones4')
    _despues('intro', INTRO_JUEGO_S, '_a_preparar')


def _a_preparar():
    # Interfaz del juego: corazón al cuadro, "Prepárate", 3-2-1, "¡Ya!"
    tabla = P.op('table_respuestas')
    total = sum(int(float(tabla[i, 0].val or 0)) for i in range(NUM_PREGUNTAS))
    cubo = int(float(tabla[NUM_PREGUNTAS - 1, 0].val or 0)) == 0   # pregunta 9: Sí = cono (triángulo), No = cubo
    nivel = 0 if total <= 3 else (1 if total <= 6 else 2)
    _set('conteo', {'a': 0, 'e': 0, 'o': 0})
    UI_JUEGO().preparar(cubo, nivel)
    _ir('PREPARATE')
    _despues('cuenta', UI_JUEGO().DURACION_PREP, '_iniciar_juego')


def _iniciar_juego():
    import time
    _set('t_juego', time.time())
    _set('muestras_bpm', [])
    _ir('JUEGO')
    _enviar_start()                       # inicia EstadoJuego
    _actividad_juego()


def _actividad_juego():
    _despues('inactivo', JUEGO_INACTIVO_MAX_S, '_juego_inactivo')


def _juego_inactivo():
    if estado() == 'JUEGO':
        debug('[Flujo] Juego sin actividad: vuelve al inicio')
        _enviar_start()                   # cancela la medición
        volver_idle()


def _falla_sensor(cancelar_arduino=True):
    if cancelar_arduino and _fase() in ('reposo', 'juego'):
        _enviar_start()                   # cancela la medición
    _cancelar(*TIMERS)
    _ir('AVISO')
    UI().mostrar_panel(HEADER_1, TXT_ERROR, 'texto')
    _despues('aviso', AVISO_S, 'volver_idle')


def _datos(m):
    campos = ['participante', 'bpm_limite', 'sup_ventana', 'sup_total',
              'bpm_max_juego', 'aciertos', 'errores', 'omitidos',
              'precision_pct', 'reaccion_prom_ms']
    valores = m.split(',')[1:]
    datos = {}
    for k, v in zip(campos, valores):
        try:
            datos[k] = float(v) if v != '' else None
        except ValueError:
            datos[k] = None
    a = datos.get('aciertos') or 0
    e = datos.get('errores') or 0
    o = datos.get('omitidos') or 0
    objetivos = a + o
    datos['puntaje'] = _puntaje_juego(a, e, o)
    UI_JUEGO().set_puntaje(datos['puntaje'])   # el score final oficial
    datos['corazon'] = _tipo_corazon(datos)
    _set('datos', datos)
    debug('[Flujo] DATA', datos)
    _cancelar('inactivo')
    _mostrar_resultados(datos)


def _tipo_corazon(datos):
    import random
    validas = [(t, b) for t, b in _get('muestras_bpm', []) if 40 <= b <= 220]
    if len(validas) < 3:
        # sin datos útiles del sensor: se elige al azar (si es tolerante)
        return random.choice(('paulatino', 'repentino')) if SENSOR_TOLERANTE else 'paulatino'
    base = datos.get('bpm_limite') or min(b for _, b in validas[:5])
    pico = max(b for _, b in validas)
    subida = pico - base
    if subida < SUBIDA_MIN_BPM:
        # el pulso casi no subió (resultado poco llamativo): al azar
        return random.choice(('paulatino', 'repentino')) if SENSOR_TOLERANTE else 'paulatino'
    meta = base + 0.8 * subida
    t80 = next(t for t, b in validas if b >= meta)
    return 'repentino' if t80 <= RAPIDO_S else 'paulatino'


def _mostrar_resultados(datos):
    tabla = P.op('table_respuestas')
    total = sum(int(float(tabla[i, 0].val or 0)) for i in range(NUM_PREGUNTAS))
    habitos = 0 if total <= 3 else (1 if total <= 6 else 2)
    c = P.op('container_color_encuesta/' + ('constant_color_bajo', 'constant_color_medio',
                                            'constant_color_alto')[habitos])
    p = datos.get('puntaje', 0)
    r = dict(
        cubo=int(float(tabla[NUM_PREGUNTAS - 1, 0].val or 0)) == 0,   # No -> cubo
        corazon=datos['corazon'],
        capacidad=0 if p < 34 else (1 if p < 67 else 2),
        habitos=habitos,
        color=(c.par.colorr.eval(), c.par.colorg.eval(), c.par.colorb.eval()),
        puntaje=p,                       # puntaje del juego de ritmo (0-100)
    )
    _ir('RESULTADOS')
    UI_JUEGO().resultados()
    UI_RES().mostrar(r)

    # Registro: fila del CSV + captura (unos frames después, cuando la
    # figura ya tiene su pose final y el símbolo del corazón en el pecho)
    import datetime
    pid = REG().siguiente_id()
    respuestas = [int(float(tabla[i, 0].val or 0)) for i in range(NUM_PREGUNTAS)]
    fila = {'id': pid, 'fecha_hora': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'puntaje_encuesta': total,
            'habitos': ('bajo', 'medio', 'alto')[habitos],
            'color': ('rojo', 'amarillo', 'verde')[habitos],
            'cabeza': 'cubo' if r['cubo'] else 'cono',
            'puntaje_juego': p, 'pose': r['capacidad'] + 1,
            'capacidad': ('baja', 'media', 'buena')[r['capacidad']],
            'corazon': datos['corazon'],
            'captura': REG().nombre_captura(pid)}
    for i, v in enumerate(respuestas):
        fila['p%d' % (i + 1)] = 'si' if v else 'no'
    for k in ('bpm_limite', 'bpm_max_juego', 'sup_ventana', 'sup_total', 'aciertos',
              'errores', 'omitidos', 'precision_pct', 'reaccion_prom_ms'):
        v = datos.get(k)
        fila[k] = '' if v is None else (int(v) if float(v).is_integer() else v)
    _set('fila_registro', fila)
    run("op({!r}).module._guardar_registro()".format(me.path), delayFrames=150)   # ~2,5 s: pose y llenado ya asentados
    _despues('fin', UI_RES().DURACION_TOTAL, 'volver_idle')  # luego: más visualizaciones


def _guardar_registro():
    fila = _get('fila_registro')
    if not fila:
        return
    REG().guardar_captura(P.op('base_ui_resultados/null_captura'), fila['id'])
    REG().guardar(fila)
    UI_RES().construir_grillas(fila)
    _set('fila_registro', None)


def _leds(encendidos):
    # LEDs encendidos en esta ronda (los usa la simulación sin Arduino)
    _set('leds_on', list(encendidos))


def _limpiar_participante():
    _leds([])
    _cancelar(*TIMERS)
    _set('pulso_ok', False)
    _set('reposo_listo', False)
    _set('datos', None)
    if _get('respondiendo'):
        _led_arduino(0)
    _set('respondiendo', False)
    P.op('constant_pregunta').par.const0value = 0
    # 9 filas en 0 (no vaciar: puntaje_total y la pregunta 9 necesitan filas)
    tabla = P.op('table_respuestas')
    tabla.setSize(NUM_PREGUNTAS, 1)
    for i in range(NUM_PREGUNTAS):
        tabla[i, 0] = 0
    if not _conectado():
        # Simulación: descarta mensajes pendientes y vuelve a empezar
        _set('tok_sim', _get('tok_sim', 0) + 1)
        _set('fase', 'espera_reposo')


def volver_idle():
    _limpiar_participante()
    _ir('IDLE')
    UI().mostrar_idle()


def ver_resultados():
    """Tecla V: muestra los resultados y las visualizaciones de la ÚLTIMA persona
    del registro, sin jugar y sin guardar a nadie nuevo (para revisar la interfaz)."""
    filas = REG().leer()
    if not filas:
        debug('[Flujo] No hay personas en el registro todavía')
        return
    fila = filas[-1]
    _cancelar(*TIMERS)
    # respuestas de esa persona -> color y cabeza de la figura
    tabla = P.op('table_respuestas')
    tabla.setSize(NUM_PREGUNTAS, 1)
    for i in range(NUM_PREGUNTAS):
        tabla[i, 0] = 1 if fila.get('p%d' % (i + 1)) == 'si' else 0
    p = int(float(fila.get('puntaje_juego') or 0))
    UI_JUEGO().set_puntaje(p)
    habitos = ('bajo', 'medio', 'alto').index(fila.get('habitos', 'medio'))
    c = P.op('container_color_encuesta/' + ('constant_color_bajo', 'constant_color_medio',
                                            'constant_color_alto')[habitos])
    r = dict(cubo=fila.get('cabeza') == 'cubo', corazon=fila.get('corazon') or 'paulatino',
             capacidad=('baja', 'media', 'buena').index(fila.get('capacidad', 'baja')),
             habitos=habitos, color=(c.par.colorr.eval(), c.par.colorg.eval(), c.par.colorb.eval()),
             puntaje=p)
    UI_RES().construir_grillas(fila)
    _ir('RESULTADOS')
    UI_JUEGO().resultados()
    UI_RES().mostrar(r)
    _despues('fin', UI_RES().DURACION_TOTAL, 'volver_idle')


def reiniciar():
    """Reinicio manual (tecla R): corta lo que esté pasando y vuelve al idle.
    Si el Arduino está midiendo (reposo o juego), cancela la medición."""
    debug('[Flujo] Reinicio manual')
    f = _fase()
    if _conectado():
        if f in ('reposo', 'juego'):
            _enviar_start()                       # cancela la medición
        elif f == 'espera_juego':
            _abortar_espera_juego()
        elif f == 'cerrando_reposo':
            _set('abortar_al_terminar_reposo', True)   # se aborta cuando llegue BPMLimite
        # cerrando_juego: el DATA que llegue se ignora (ya no estamos en JUEGO)
    volver_idle()


def _abortar_espera_juego():
    # El Arduino espera para empezar el juego: un '\n' lo iniciaría.
    # Se inicia y se cancela enseguida, así vuelve a esperar el reposo.
    _enviar_start()
    run("op({!r}).module._enviar_start()".format(me.path), delayMilliSeconds=1500)


# ============================================================
#  Simulación del Arduino (solo si serial1 no está conectado)
# ============================================================
def _sim(seg, texto):
    tok = _get('tok_sim', 0)
    run("op({!r}).module._sim_linea({}, {!r})".format(me.path, tok, texto),
        delayMilliSeconds=int(seg * 1000))


def _sim_linea(tok, texto):
    if _get('tok_sim', 0) == tok:
        linea(texto)


def _sim_ronda(tok, n):
    # Igual que JuegoRitmo.h: 1 o 2 LEDs por ronda; 5 rondas lentas y luego rápidas
    import random
    if _get('tok_sim', 0) != tok or _fase() != 'juego':
        return
    quedaron = len(_get('leds_on', []))
    if n > 0 and quedaron:
        linea('[Juego] Ronda {}: omitidos={}'.format(n, quedaron))
    linea('latido  BPM: {}'.format(random.randint(95, 135)))
    k = sorted(random.sample(range(1, 5), random.choice((1, 2))))
    linea('[Juego] Ronda {} -> botones: {}'.format(n + 1, ' '.join(map(str, k))))
    dur = 1.6 if n < 5 else 0.8
    run("op({!r}).module._sim_ronda({}, {})".format(me.path, tok, n + 1),
        delayMilliSeconds=int(dur * 1000))


def _sim_start():
    f = _fase()
    if f == 'espera_reposo':
        _sim(0.2, '=== EstadoReposo: midiendo 1 minuto... ===')
        _sim(1.5, 'latido  BPM: 78')
        _sim(60, '=== Fin de EstadoReposo ===')
        _sim(60.1, 'BPMLimite = 85')
    elif f == 'espera_juego':
        _sim(0.2, '=== EstadoJuego: midiendo 1 minuto... ===')
        run("op({!r}).module._sim_ronda({}, 0)".format(me.path, _get('tok_sim', 0)),
            delayMilliSeconds=300)
        _sim(60, '=== Fin de EstadoJuego ===')
        _sim(60.1, 'DATA,1,85,3,5,120,40,5,10,72.7,450')
    else:
        # Cancelar: se descartan los mensajes simulados pendientes
        _set('tok_sim', _get('tok_sim', 0) + 1)
        linea('>> Medición cancelada con START.')
