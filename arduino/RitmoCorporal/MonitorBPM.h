#ifndef MONITOR_BPM_H
#define MONITOR_BPM_H

#include <Arduino.h>
#include "Salida.h"
#include "Config.h"
#include "UmbralAuto.h"

// Debe declararse ANTES de incluir la librería
#if !USAR_INTERRUPCIONES_PULSO
  #define USE_ARDUINO_INTERRUPTS false
#endif
#include <PulseSensorPlayground.h>

// Envuelve la librería PulseSensorPlayground: lectura de BPM y validación.
class MonitorBPM {
  private:
    PulseSensorPlayground sensor;
    int pinSensor;
    int pinLed;
    int umbral;
    UmbralAuto umbralAuto;

    // Igual que el sketch original: el BPM se toma en cada latido detectado
    // (sawStartOfBeat) y se conserva hasta el siguiente.
    int ultimoBPM = 0;
    unsigned long ultimoLatidoMs = 0;

    // true = el sensor sigue leyendo, pero no imprime los latidos por serial
    bool silenciado = false;

    // Simulación (SIMULAR_PULSO en Config.h)
    int bpmObjetivo = BPM_SIM_REPOSO;
    float bpmSim = BPM_SIM_REPOSO;
    unsigned long proxLatidoSim = 0;

  public:
    MonitorBPM(int pinSensorAnalogico, int pinLedLatido, int umbralSenal)
      : umbralAuto(umbralSenal, AMPLITUD_MINIMA) {
      pinSensor = pinSensorAnalogico;
      pinLed = pinLedLatido;
      umbral = umbralSenal;
    }

    void begin() {
      sensor.analogInput(pinSensor);
      sensor.blinkOnPulse(pinLed);
      sensor.setThreshold(umbral);

      if (sensor.begin()) {
        Log.println(F("pulseSensor listo."));
      } else {
        Log.println(F("ERROR: pulseSensor.begin() falló: el sensor NO está midiendo."));
        Log.println(F("       Prueba USAR_INTERRUPCIONES_PULSO = false en Config.h"));
        Log.println(F("       y revisa que el cable de señal esté en A0."));
      }
    }

    // Silencia (true) o activa (false) la impresión de latidos
    void silenciar(bool s) { silenciado = s; }

    // Solo con SIMULAR_PULSO: hacia qué BPM va el pulso simulado
    void setObjetivoSimulado(int bpm) { bpmObjetivo = bpm; }

    // Último BPM medido (0 = sin pulso). Llamar en cada vuelta del loop.
    // Si pasan SIN_LATIDO_MS sin detectar un latido, se considera sin señal.
    int leer() {
      if (SIMULAR_PULSO) return latidoSimulado();
#if !USAR_INTERRUPCIONES_PULSO
      sensor.sawNewSample();  // muestreo manual: hay que llamarlo en cada vuelta
#endif

      // La biblioteca recalcula su umbral tras cada latido y lo reinicia si pierde
      // la señal; por eso se vuelve a fijar en cada vuelta del loop.
      int umbralNuevo = umbralAuto.actualizar(sensor.getLatestSample(), millis());
      if (UMBRAL_AUTOMATICO) sensor.setThreshold(umbralNuevo);

      if (sensor.sawStartOfBeat()) {
        ultimoBPM = sensor.getBeatsPerMinute();
        ultimoLatidoMs = millis();

        if (MOSTRAR_LATIDOS && !silenciado) {
          Log.print(F("\xE2\x99\xA5 latido  BPM: "));
          Log.print(ultimoBPM);
          if (!esValido(ultimoBPM)) Log.print(F("  (descartado: fuera de rango)"));
          Log.println();
        }
      }

      // Sensor tolerante: sin latidos reales -> pulso simulado (no se pausa nada)
      if (RELLENAR_SIN_SENAL && (millis() - ultimoLatidoMs) > SIN_LATIDO_MS) {
        return latidoSimulado();
      }

      if (ultimoBPM != 0 && (millis() - ultimoLatidoMs) > SIN_LATIDO_MS) {
        ultimoBPM = 0;
      }
      return ultimoBPM;
    }

    // Latido falso cada 60000/BPM ms; el BPM se acerca de a poco al objetivo
    // (lo usan SIMULAR_PULSO y RELLENAR_SIN_SENAL)
    int latidoSimulado() {
      unsigned long ahora = millis();
      if (ahora >= proxLatidoSim) {
        if (bpmSim < bpmObjetivo) bpmSim = min((float)bpmObjetivo, bpmSim + 2.0);
        else if (bpmSim > bpmObjetivo) bpmSim = max((float)bpmObjetivo, bpmSim - 2.0);
        ultimoBPM = (int)bpmSim + random(-2, 3);
        proxLatidoSim = ahora + 60000UL / max(ultimoBPM, 30);
        if (MOSTRAR_LATIDOS && !silenciado) {
          Log.print(F("\xE2\x99\xA5 latido  BPM: "));
          Log.println(ultimoBPM);
        }
      }
      return ultimoBPM;
    }

    // Señal cruda de los últimos segundos, para diagnosticar contacto y cableado
    void imprimirSenal() const {
      Log.print(F("  [min="));
      Log.print(umbralAuto.getMinimo());
      Log.print(F(" max="));
      Log.print(umbralAuto.getMaximo());
      Log.print(F(" umbral="));
      Log.print(UMBRAL_AUTOMATICO ? umbralAuto.getUmbral() : umbral);
      Log.println(F("]"));
    }

    // Válido = dentro de [BPM_VALIDO_MIN, BPM_VALIDO_MAX]
    bool esValido(int bpm) const {
      return (bpm >= BPM_VALIDO_MIN && bpm <= BPM_VALIDO_MAX);
    }
};

#endif
