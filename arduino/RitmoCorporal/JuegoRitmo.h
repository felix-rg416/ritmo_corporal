#ifndef JUEGO_RITMO_H
#define JUEGO_RITMO_H

#include <Arduino.h>
#include "Salida.h"
#include "Config.h"
#include "LucesBotones.h"

// Juego de ritmo: en cada ronda se encienden 1 o 2 LEDs y la persona debe
// presionar sus botones.
//   - Acierto : presionó un botón cuyo LED estaba encendido (se mide la
//               reacción en ms desde que empezó la ronda).
//   - Error   : presionó un botón cuyo LED estaba apagado.
//   - Omitido : el LED seguía encendido cuando terminó la ronda.
//   - Precisión = aciertos / (aciertos + errores + omitidos).
//   - Objetivos = botones que se pidieron presionar en total (aciertos + omitidos).
//   - Puntaje   = (aciertos - errores) / objetivos, de 0 a 100. Los errores
//                 restan para que apretar todo al azar no dé buen puntaje.
// Las primeras RONDAS_LENTAS rondas duran PASO_LENTO_MS (calentamiento).
//
// El tiempo lo entrega el .ino (reloj de la medición), así el juego se
// congela solo cuando la medición está en pausa por BPM = 0.
class JuegoRitmo {
private:
  LucesBotones luces;

  bool activo = false;
  int rondaActual = -1;
  unsigned long inicioRondaMs = 0;
  int ledAEvitar = -1;  // primer LED del patrón anterior (para no repetirlo)
  unsigned long ultimoEventoBotonMs[NUM_BOTONES];

  int aciertos = 0;
  int errores = 0;
  int omitidos = 0;
  unsigned long sumaReaccionMs = 0;

  unsigned long duracionRonda() const {
    return (rondaActual < RONDAS_LENTAS) ? PASO_LENTO_MS : PASO_NORMAL_MS;
  }

  int primerLedEncendido() const {
    for (uint8_t i = 0; i < NUM_BOTONES; i++) {
      if (luces.getEstadoLed(i)) return i;
    }
    return -1;
  }

  void nuevaRonda(unsigned long msMedicion) {
    rondaActual++;
    luces.generarNuevoPatron(ledAEvitar);
    ledAEvitar = primerLedEncendido();
    inicioRondaMs = msMedicion;

    Log.print(F("[Juego] Ronda "));
    Log.print(rondaActual + 1);
    Log.print(rondaActual < RONDAS_LENTAS ? " (lenta)" : "");
    Log.print(F(" -> botones:"));
    for (uint8_t i = 0; i < NUM_BOTONES; i++) {
      if (luces.getEstadoLed(i)) {
        Log.print(F(" "));
        Log.print(i + 1);
      }
    }
    Log.println();
  }

  // Cuenta como omitidos los LEDs que quedaron encendidos
  void cerrarRonda() {
    int sinPresionar = 0;
    for (uint8_t i = 0; i < NUM_BOTONES; i++) {
      if (luces.getEstadoLed(i)) sinPresionar++;
    }
    if (sinPresionar > 0) {
      omitidos += sinPresionar;
      Log.print(F("[Juego] Ronda "));
      Log.print(rondaActual + 1);
      Log.print(F(": omitidos="));
      Log.println(sinPresionar);
    }
  }

  void procesarPulsacion(uint8_t indice, unsigned long msMedicion) {
    Log.print(F("[Juego] Boton "));
    Log.print(indice + 1);

    if (luces.getEstadoLed(indice)) {
      unsigned long reaccion = msMedicion - inicioRondaMs;
      luces.apagarLed(indice);
      aciertos++;
      sumaReaccionMs += reaccion;
      Log.print(F(": ACIERTO  reaccion="));
      Log.print(reaccion);
      Log.println(F(" ms"));
    } else {
      errores++;
      Log.println(F(": ERROR (su LED no estaba encendido)"));
    }
  }

  void leerBotones(unsigned long msMedicion) {
    bool presionado = false;
    int i;
    while ((i = luces.revisarBotones(presionado)) != -1) {
      unsigned long ahora = millis();
      if (ahora - ultimoEventoBotonMs[i] < ANTIREBOTE_MS) continue;  // rebote
      ultimoEventoBotonMs[i] = ahora;
      if (presionado) procesarPulsacion(i, msMedicion);
    }
  }

public:
  JuegoRitmo()
    : luces(PINES_LEDS, PINES_BOTONES, NUM_BOTONES) {
    for (uint8_t i = 0; i < NUM_BOTONES; i++) ultimoEventoBotonMs[i] = 0;
  }

  void begin() {
    luces.begin();
    randomSeed(analogRead(A5));  // A5 sin conectar: semilla distinta en cada encendido
  }

  void iniciar(unsigned long msMedicion) {
    activo = true;
    rondaActual = -1;
    ledAEvitar = -1;
    aciertos = 0;
    errores = 0;
    omitidos = 0;
    sumaReaccionMs = 0;
    nuevaRonda(msMedicion);
  }

  void detener() {
    // Si el juego estaba activo, los LEDs de la última ronda que quedaron
    // sin presionar cuentan como omitidos (así los objetivos quedan completos)
    if (activo) cerrarRonda();
    activo = false;
    luces.apagarTodos();
  }

  // Llamar en cada vuelta del loop con el tiempo de la medición (ms)
  void actualizar(unsigned long msMedicion) {
    if (!activo) return;

    leerBotones(msMedicion);

    if (msMedicion - inicioRondaMs >= duracionRonda()) {
      cerrarRonda();
      nuevaRonda(msMedicion);
    }
  }

  // Mientras la medición está en pausa se ignoran las pulsaciones
  void descartarPulsaciones() {
    bool presionado = false;
    while (luces.revisarBotones(presionado) != -1) {}
  }

  // ---------- Resultados (para la línea DATA) ----------
  int getAciertos() const {
    return aciertos;
  }
  int getErrores() const {
    return errores;
  }
  int getOmitidos() const {
    return omitidos;
  }

  // Botones que se pidieron presionar en total
  int getObjetivos() const {
    return aciertos + omitidos;
  }

  // -1 = sin datos
  float getPrecisionPct() const {
    int total = aciertos + errores + omitidos;
    return (total > 0) ? (100.0f * aciertos / total) : -1.0f;
  }

  // -1 = sin aciertos
  long getReaccionPromedioMs() const {
    return (aciertos > 0) ? (long)(sumaReaccionMs / aciertos) : -1L;
  }

  // Puntaje de 0 a 100: (aciertos - errores) / objetivos. -1 = sin datos
  int getPuntaje() const {
    int objetivos = getObjetivos();
    if (objetivos <= 0) return -1;
    int neto = aciertos - errores;
    if (neto < 0) neto = 0;
    return (int)(100.0f * neto / objetivos + 0.5f);
  }

  const char* getNivelPuntaje() const {
    int p = getPuntaje();
    if (p < 0) return "sin datos";
    if (p >= PUNTAJE_EXCELENTE_MIN) return "EXCELENTE";
    if (p >= PUNTAJE_BUENO_MIN) return "BUENO";
    if (p >= PUNTAJE_MEDIO_MIN) return "MEDIO";
    return "BAJO";
  }

  // Mensaje final: "De 105 botones, apretaste 15 ... tu puntaje es BAJO"
  void imprimirPuntaje() const {
    int objetivos = getObjetivos();

    Log.println(F("=== Puntaje del juego de ritmo ==="));
    if (objetivos <= 0) {
      Log.println(F("No hubo botones para puntuar."));
      return;
    }

    Log.print(F("De "));
    Log.print(objetivos);
    Log.print(F(" botones, apretaste bien "));
    Log.print(aciertos);
    Log.print(F(" (errores: "));
    Log.print(errores);
    Log.print(F(", omitidos: "));
    Log.print(omitidos);
    Log.println(F(")"));

    Log.print(F("PUNTAJE: "));
    Log.print(getPuntaje());
    Log.print(F(" / 100  ->  tu puntaje es "));
    Log.println(getNivelPuntaje());
  }

  void imprimirResumen() const {
    int total = aciertos + errores + omitidos;

    Log.println(F("--- Resumen del juego de ritmo ---"));
    Log.print(F("Rondas iniciadas = "));
    Log.println(rondaActual + 1);
    Log.print(F("Aciertos = "));
    Log.println(aciertos);
    Log.print(F("Errores = "));
    Log.println(errores);
    Log.print(F("Omitidos = "));
    Log.println(omitidos);

    Log.print(F("Precision = "));
    if (total > 0) {
      Log.print(100.0 * aciertos / total, 1);
      Log.println(F(" %"));
    } else {
      Log.println(F("sin datos"));
    }

    Log.print(F("Reaccion promedio = "));
    if (aciertos > 0) {
      Log.print(sumaReaccionMs / aciertos);
      Log.println(F(" ms"));
    } else {
      Log.println(F("sin aciertos"));
    }
  }

  // Encuesta: deja encendido solo el LED n (1..4); n = 0 apaga todos
  void encenderSolo(int n) {
    luces.apagarTodos();
    if (n >= 1 && n <= luces.getCantidad() && LED_ACTIVO[n - 1]) luces.encenderLed(n - 1);
  }

  // Lee los botones 1..4 en estados de espera (Idle / Encuesta) y avisa por serial
  void revisarBotonesEnEspera() {
    bool presionado = false;
    int i;
    while ((i = luces.revisarBotones(presionado)) != -1) {
      unsigned long ahora = millis();
      if (ahora - ultimoEventoBotonMs[i] < ANTIREBOTE_MS) continue;
      ultimoEventoBotonMs[i] = ahora;
      if (presionado) {
        Log.print(F("BTN,"));
        Log.println(i + 1);  // Envía BTN,1 .. BTN,4
      }
    }
  }
};

#endif
