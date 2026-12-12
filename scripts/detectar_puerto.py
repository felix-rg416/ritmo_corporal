# Detecta solo en qué puerto COM está el Arduino (sketch RitmoCorporal).
#
# Abre un puerto, espera ~3 s y revisa si llegó algún mensaje del Arduino
# (al abrir el puerto el Arduino se reinicia y saluda con
# "pulseSensor listo." / "--- Participante N ---"). Si no, prueba el siguiente.
#
# OJO rendimiento: abrir un puerto que no responde congela TD varios segundos.
# Por eso:
#   - Si no lo encuentra, serial1 queda APAGADO (no reintenta solo).
#   - Al enchufar un USB (onDeviceChange) solo prueba los puertos NUEVOS.
#
# Uso manual:  op('script_puerto').module.buscar()
#
# INTERRUPTOR: constant_arduino -> conectar
#   0 = Touch suelta el puerto y NO lo busca (para subir código con Arduino IDE)
#   1 = Touch busca y se conecta solo al Arduino
# También: op('script_puerto').module.desconectar() / conectar()

ESPERA_FRAMES = 180  # ~3 s a 60 fps


def habilitado():
    k = me.parent().op('constant_arduino')
    return k is None or k['conectar'].eval() >= 0.5


def desconectar():
    """Suelta el puerto COM para que lo use Arduino IDE."""
    k = me.parent().op('constant_arduino')
    if k is not None:
        k.par.const0value = 0
    me.store('buscando', False)
    _serial().par.active = False
    debug('[Arduino] Desconectado: el puerto queda libre para Arduino IDE.')


def conectar():
    """Vuelve a buscar el Arduino (cierra antes el Monitor Serie del IDE)."""
    k = me.parent().op('constant_arduino')
    if k is not None:
        k.par.const0value = 1
    me.store('buscando', False)
    # al abrir el puerto el Arduino se reinicia: queda esperando el reposo
    me.parent().op('script_flujo').module._set('fase', 'espera_reposo')
    buscar()
PALABRAS = ('pulseSensor', 'Participante', 'Presiona START',
            'BTN,', 'DATA,', '===')


def _serial():
    return me.parent().op('serial_arduino')


def buscando():
    return me.fetch('buscando', False)


def _puertos_bluetooth():
    # Los COM "sobre el vínculo Bluetooth" congelan Touch al abrirlos: se saltan
    import subprocess
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-Command',
                            "Get-CimInstance Win32_PnPEntity | Where-Object { $_.Name -match 'Bluetooth.*\\(COM\\d+\\)' } "
                            "| Select-Object -ExpandProperty Name"],
                           capture_output=True, text=True, timeout=10,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        import re
        return [('com' + n).lower() for n in re.findall(r'\(COM(\d+)\)', r.stdout)]
    except Exception:
        return []


def _puertos_usb():
    # Puertos que Windows reconoce como placa USB (Arduino, CH340, "Dispositivo serie USB"...)
    import subprocess
    import re
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-Command',
                            "Get-CimInstance Win32_PnPEntity | Where-Object { $_.Name -match '\\(COM\\d+\\)' } "
                            "| Select-Object -ExpandProperty Name"],
                           capture_output=True, text=True, timeout=10,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        usb = []
        for linea in r.stdout.splitlines():
            m = re.search(r'\(COM(\d+)\)', linea)
            if m and 'bluetooth' not in linea.lower() and \
                    re.search(r'arduino|usb|ch340|ch910|cp210|ftdi', linea, re.I):
                usb.append('com' + m.group(1))
        return usb
    except Exception:
        return []


def _conectar_directo(puerto):
    s = _serial()
    s.par.active = False
    s.par.port = puerto
    s.par.clear.pulse()
    s.par.active = True
    me.store('puerto_ok', puerto)
    me.store('buscando', False)
    debug('[Arduino] Conectado en ' + puerto + ' (placa USB)')


def buscar(solo_nuevos=False):
    if not habilitado():
        _serial().par.active = False
        return
    if buscando():
        return
    s = _serial()
    # 1) Si Windows muestra una placa USB, se conecta directo (el sketch no
    #    siempre saluda al abrir el puerto, así que no se espera mensaje)
    usb = [p for p in _puertos_usb() if p in [m.lower() for m in s.par.port.menuNames]]
    if usb:
        if not (s.par.active.eval() and s.par.port.eval().lower() in usb):
            _conectar_directo(usb[0])
        return
    # 2) Si no, se prueban los puertos uno a uno (menos los Bluetooth)
    bt = _puertos_bluetooth()
    puertos = [p for p in s.par.port.menuNames if p.lower() not in bt]
    conocidos = me.fetch('puertos_conocidos', [])
    me.store('puertos_conocidos', puertos)

    if solo_nuevos:
        # Si el puerto que estaba funcionando sigue ahí, no tocar nada
        if s.par.active.eval() and s.par.port.eval() in puertos:
            return
        puertos = [p for p in puertos if p not in conocidos]

    if not puertos:
        if not solo_nuevos:
            debug('[Arduino] No hay puertos COM. ¿Está enchufado el USB?')
        s.par.active = False
        return

    ultimo = me.fetch('puerto_ok', '')
    if ultimo in puertos:
        puertos.remove(ultimo)
        puertos.insert(0, ultimo)
    me.store('buscando', True)
    _probar(puertos, 0)


def _probar(puertos, i):
    s = _serial()
    if not habilitado():                 # lo apagaron a mitad de la búsqueda
        me.store('buscando', False)
        s.par.active = False
        return
    if i >= len(puertos):
        me.store('buscando', False)
        s.par.active = False
        debug('[Arduino] No respondió en: ' + ', '.join(puertos) +
              '. serial1 queda apagado hasta que se enchufe.')
        return
    s.par.active = False
    s.par.port = puertos[i]
    s.par.clear.pulse()
    s.par.active = True
    debug('[Arduino] Probando ' + puertos[i] + '...')
    run("op({!r}).module._verificar({!r}, {})".format(me.path, puertos, i),
        delayFrames=ESPERA_FRAMES)


def _verificar(puertos, i):
    s = _serial()
    if any(p in s.text for p in PALABRAS):
        me.store('puerto_ok', puertos[i])
        me.store('buscando', False)
        debug('[Arduino] Conectado en ' + puertos[i])
    else:
        _probar(puertos, i + 1)
