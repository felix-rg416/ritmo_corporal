/*  RitmoCorporal: medición de BPM (reposo + juego) y juego de ritmo
 *
 *  Flujo por participante (botón START = pin 10, o ENTER por serial):
 *    1) START -> EstadoReposo: 1 minuto midiendo BPM, sin juego.
 *       El BPM válido más alto de los últimos 10 s queda como BPMLimite.
 *    2) START -> EstadoJuego: 1 minuto con el juego de ritmo y el BPM
 *       medido a la vez. Se cuentan las superaciones del BPMLimite
 *       (todo el minuto y, por separado, la ventana de segundos 10 a 35).
 *    3) Al terminar: resultado de BPM, resumen del juego, línea DATA y
 *       vuelta al estado inicial para el siguiente participante.
 *
 *  START durante una medición la cancela y vuelve al inicio (mismo
 *  participante, no se guarda nada).
 *
 *  Mientras se espera START no se imprime nada del sensor (el sensor sigue
 *  leyendo por debajo, pero la salida por serial queda en silencio).
 *
 *  Reglas de las mediciones:
 *    - Solo son válidos los BPM entre BPM_VALIDO_MIN y BPM_VALIDO_MAX.
 *    - Si el sensor entrega BPM = 0, la medición (y el juego) se pausa
 *      hasta que vuelva a detectar pulso.
 *
 *  Línea de datos (registrador_participantes.py / TouchDesigner):
 *    DATA,participante,BPMLimite,sup_ventana,sup_total,BPMmax_juego,
 *         aciertos,errores,omitidos,precision_pct,reaccion_prom_ms
 *
 *  Archivos:
 *    Config.h         pines y valores editables
 *    RelojMedicion.h  reloj de 1 minuto con pausa si BPM = 0
 *    MonitorBPM.h     sensor de pulso (PulseSensorPlayground) y validación
 *    UmbralAuto.h     umbral del sensor que sigue a la señal
 *    AnalisisBPM.h    BPMLimite, superaciones, máximos y salida DATA
 *    BotonInicio.h    botón START (pin 10) con antirrebote y ENTER serial
 *    JuegoRitmo.h     rondas de LEDs, reacción en ms y precisión
 *    LucesBotones.h   LEDs y botones del juego (sin cambios)
 */

#include "Config.h"
#include "Salida.h"
#include "RelojMedicion.h"
#include "MonitorBPM.h"
#include "AnalisisBPM.h"
#include "BotonInicio.h"
#include "JuegoRitmo.h"

// ---------- Estados ----------
enum Estado {
  ESPERA_REPOSO,
  REPOSO,
  ESPERA_JUEGO,
  JUEGO
};
Estado estado = ESPERA_REPOSO;

// ---------- Objetos ----------
MonitorBPM monitor(PIN_PULSO, LED_BUILTIN, UMBRAL_SENAL);
RelojMedicion reloj;
AnalisisBPM analisis;
BotonInicio botonInicio(PIN_START);
JuegoRitmo juego;


void avisarInicio(const char* nombreEstado) {
  Log.print(F("Presiona START (pin 10) o ENTER para iniciar "));
  Log.print(nombreEstado);
  Log.println(F(" (1 minuto)."));
}

void prepararNuevoParticipante() {
  analisis.reiniciarParticipante();
  juego.detener();
  estado = ESPERA_REPOSO;

  Log.println();
  Log.print(F("--- Participante "));
  Log.print(analisis.getParticipante());
  Log.println(F(" ---"));
  avisarInicio("EstadoReposo");
}

// Serial Plotter: un punto cada PLOTTER_CADA_MS con el BPM en vivo,
// el BPMLimite (0 hasta que termina el reposo) y el rango válido.
// Solo grafica durante las mediciones; en espera de START no envía nada.
void graficarBPM() {
  static unsigned long ultimoMs = 0;
  if (!MODO_PLOTTER) return;
  if (estado == ESPERA_REPOSO || estado == ESPERA_JUEGO) return;
  if (millis() - ultimoMs < PLOTTER_CADA_MS) return;
  ultimoMs = millis();

  Serial.print(F("BPM:"));
  Serial.print(monitor.leer());
  Serial.print(F(",BPMLimite:"));
  Serial.print(analisis.getBPMLimite());
  Serial.print(F(",Min:"));
  Serial.print(BPM_VALIDO_MIN);
  Serial.print(F(",Max:"));
  Serial.println(BPM_VALIDO_MAX);
}

// Mientras se espera START: el sensor sigue leyendo, pero solo imprime
// el BPM cada segundo si MOSTRAR_SENSOR_EN_ESPERA es true.
void mostrarSensorEnEspera() {
  static unsigned long ultimoMs = 0;
  int bpm = monitor.leer();  // en muestreo manual, esto también toma las muestras

  if (!MOSTRAR_SENSOR_EN_ESPERA) return;
  if (millis() - ultimoMs < 1000) return;
  ultimoMs = millis();

  Log.print(F("[Sensor] BPM="));
  Log.print(bpm);
  if (bpm == 0) Log.print(F("  (sin señal)"));
  else if (!monitor.esValido(bpm)) Log.print(F("  (fuera de rango, se descartaría)"));
  else Log.print(F("  (válido)"));
  monitor.imprimirSenal();
}

void cancelarMedicion() {
  Log.println(F(">> Medición cancelada con START. Se descartan los datos de este intento."));
  prepararNuevoParticipante();
}


// ---------- Un paso de cada estado ----------

void pasoReposo() {
  int bpm = monitor.leer();
  reloj.actualizar(bpm);

  if (reloj.terminado(DURACION_SEG)) {
    if (analisis.cerrarReposo()) {
      estado = ESPERA_JUEGO;
      avisarInicio("EstadoJuego");
    } else {
      estado = ESPERA_REPOSO;
      Log.println(F("Repite el reposo."));
      avisarInicio("EstadoReposo");
    }
    return;
  }

  if (reloj.nuevoSegundo()) {
    analisis.registrarReposo(reloj.segundo(), bpm, monitor.esValido(bpm));
  }
}

void pasoJuego() {
  int bpm = monitor.leer();
  reloj.actualizar(bpm);

  if (reloj.terminado(DURACION_SEG)) {
    juego.detener();
    analisis.imprimirResultado();
    juego.imprimirResumen();
    juego.imprimirPuntaje();
    analisis.imprimirLineaDatos(juego.getAciertos(), juego.getErrores(), juego.getOmitidos(),
                                juego.getPrecisionPct(), juego.getReaccionPromedioMs());

    analisis.siguienteParticipante();
    prepararNuevoParticipante();  // vuelve al estado inicial
    return;
  }

  if (reloj.estaPausado()) {
    juego.descartarPulsaciones();
    return;
  }

  juego.actualizar(reloj.ms());

  if (reloj.nuevoSegundo()) {
    analisis.registrarJuego(reloj.segundo(), bpm, monitor.esValido(bpm));
  }
}


void setup() {
  Serial.begin(115200);

  monitor.begin();
  botonInicio.begin();
  juego.begin();

  prepararNuevoParticipante();
}


void loop() {
  bool start = botonInicio.presionado();

  // LED de la respuesta de la encuesta (Touch manda '0'..'4'). En el juego no.
  if (ledPedido >= 0) {
    if (estado != JUEGO) juego.encenderSolo(ledPedido);
    ledPedido = -1;
  }

  // En espera de START el sensor sigue leyendo, pero sin imprimir latidos
  monitor.silenciar(estado == ESPERA_REPOSO || estado == ESPERA_JUEGO);

  graficarBPM();

  // Solo sin sensor (SIMULAR_PULSO): en el juego el pulso simulado sube
  monitor.setObjetivoSimulado(estado == JUEGO ? BPM_SIM_JUEGO : BPM_SIM_REPOSO);

  switch (estado) {

    case ESPERA_REPOSO:
      mostrarSensorEnEspera();
      juego.revisarBotonesEnEspera();  // Detecta cualquier botón (1..4) para salir del Idle y encuesta
      if (start) {
        analisis.iniciarReposo();
        reloj.iniciar();
        estado = REPOSO;
        Log.println(F("=== EstadoReposo: midiendo 1 minuto... ==="));
      }
      break;

    case REPOSO:
      if (start) { cancelarMedicion(); break; }   // START (o ENTER de Touch) cancela
      juego.revisarBotonesEnEspera();  // Botones para las instrucciones y la encuesta (BTN,n)
      pasoReposo();
      break;

    case ESPERA_JUEGO:
      mostrarSensorEnEspera();
      juego.revisarBotonesEnEspera();  // Detecta botones en espera de juego
      if (start) {
        analisis.iniciarJuego();
        reloj.iniciar();
        juego.iniciar(0);
        estado = JUEGO;
        Log.println(F("=== EstadoJuego: midiendo 1 minuto... ==="));
      }
      break;

    case JUEGO:
      if (start) { cancelarMedicion(); break; }   // START (o ENTER de Touch) cancela
      pasoJuego();
      break;
  }

#if USAR_INTERRUPCIONES_PULSO
  delay(5);
#endif  // sin interrupciones el loop debe correr libre para no perder muestras
}
