#ifndef ANALISIS_BPM_H
#define ANALISIS_BPM_H

#include <Arduino.h>
#include "Salida.h"
#include "Config.h"

// Guarda y calcula los datos de BPM de cada participante:
// BPMLimite (reposo), superaciones y BPM máximo (juego).
class AnalisisBPM {
  private:
    int participante = 1;   // se incrementa solo; vuelve a 1 si se reinicia el Arduino
    int bpmLimite = 0;
    int bpmMaxReposo = 0;
    int bpmMaxJuego = 0;          // máximo válido de todo el minuto de juego
    int supVentana = 0;           // segundos JUEGO_DESDE_SEG..JUEGO_HASTA_SEG
    int supTotal = 0;             // todo el minuto
    bool estabaSobreLimite = false;

  public:
    int getParticipante() const { return participante; }
    int getBPMLimite() const { return bpmLimite; }
    void siguienteParticipante() { participante++; }

    // Deja todo en cero para un participante nuevo (no cambia el número)
    void reiniciarParticipante() {
      bpmLimite = 0;
      bpmMaxReposo = 0;
      bpmMaxJuego = 0;
      supVentana = 0;
      supTotal = 0;
      estabaSobreLimite = false;
    }

    // ---------- EstadoReposo ----------
    void iniciarReposo() {
      bpmMaxReposo = 0;
    }

    void registrarReposo(int seg, int bpm, bool valido) {
      if (valido && seg >= REPOSO_DESDE_SEG && bpm > bpmMaxReposo) {
        bpmMaxReposo = bpm;
      }

      Log.print(F("[Reposo] s="));
      Log.print(seg);
      Log.print(F("  BPM="));
      Log.print(bpm);
      if (!valido) Log.print(F(" (descartado)"));
      Log.print(F("  max(últ.10s)="));
      Log.println(bpmMaxReposo);
    }

    // Fija el BPMLimite. Devuelve false si no hubo BPM válidos.
    bool cerrarReposo() {
      Log.println(F("=== Fin de EstadoReposo ==="));
      if (bpmMaxReposo == 0) {
        Log.println(F("Sin BPM válidos en los últimos 10 s: no se pudo fijar el BPMLimite."));
        return false;
      }
      bpmLimite = bpmMaxReposo;
      Log.print(F("BPMLimite = "));
      Log.println(bpmLimite);
      return true;
    }

    // ---------- EstadoJuego ----------
    void iniciarJuego() {
      supVentana = 0;
      supTotal = 0;
      bpmMaxJuego = 0;
      estabaSobreLimite = false;
    }

    void registrarJuego(int seg, int bpm, bool valido) {
      if (valido) {
        bool sobreLimite = (bpm > bpmLimite);
        bool cuenta = CONTAR_CRUCES ? (sobreLimite && !estabaSobreLimite)
                                    : sobreLimite;
        bool enVentana = (seg >= JUEGO_DESDE_SEG && seg <= JUEGO_HASTA_SEG);

        if (cuenta) {
          supTotal++;                     // todo el minuto
          if (enVentana) supVentana++;    // solo la ventana
        }
        estabaSobreLimite = sobreLimite;

        if (bpm > bpmMaxJuego) bpmMaxJuego = bpm;
      }

      Log.print(F("[Juego] s="));
      Log.print(seg);
      Log.print(F("  BPM="));
      Log.print(bpm);
      if (!valido) Log.print(F(" (descartado)"));
      Log.print(F("  max="));
      Log.print(bpmMaxJuego);
      Log.print(F("  sup.ventana="));
      Log.print(supVentana);
      Log.print(F("  sup.total="));
      Log.println(supTotal);
    }

    // ---------- Resultados ----------
    void imprimirResultado() const {
      bool maxEnRango = (bpmMaxJuego >= BPM_MAX_JUEGO_MIN && bpmMaxJuego <= BPM_MAX_JUEGO_MAX);

      Log.println(F("=== Fin de EstadoJuego ==="));
      Log.print(F("BPMLimite = "));
      Log.println(bpmLimite);
      Log.print(F("Superaciones en ventana (s "));
      Log.print(JUEGO_DESDE_SEG);
      Log.print(F("-"));
      Log.print(JUEGO_HASTA_SEG);
      Log.print(F(") = "));
      Log.println(supVentana);
      Log.print(F("Superaciones totales (s 0-"));
      Log.print(DURACION_SEG - 1);
      Log.print(F(") = "));
      Log.println(supTotal);
      Log.print(F("BPM maximo en el juego = "));
      Log.println(bpmMaxJuego);
      Log.print(F("Rango esperado del BPM maximo ("));
      Log.print(BPM_MAX_JUEGO_MIN);
      Log.print(F("-"));
      Log.print(BPM_MAX_JUEGO_MAX);
      Log.print(F("): "));
      Log.println(maxEnRango ? "EN RANGO" : "FUERA DE RANGO");

      Log.print(F("RESULTADO: Se registraron un total de "));
      Log.print(supVentana);
      Log.println(F(" superaciones en la ventana de juego."));
    }

    // Línea de datos del participante (para el registrador / TouchDesigner):
    //   DATA,participante,BPMLimite,sup_ventana,sup_total,BPMmax_juego,
    //        aciertos,errores,omitidos,precision_pct,reaccion_prom_ms
    // precision < 0 o reaccion < 0 significan "sin datos" y quedan como campo vacío.
    void imprimirLineaDatos(int aciertos, int errores, int omitidos,
                            float precisionPct, long reaccionPromMs) const {
      Log.print(F("DATA,"));
      Log.print(participante);
      Log.print(F(","));
      Log.print(bpmLimite);
      Log.print(F(","));
      Log.print(supVentana);
      Log.print(F(","));
      Log.print(supTotal);
      Log.print(F(","));
      Log.print(bpmMaxJuego);
      Log.print(F(","));
      Log.print(aciertos);
      Log.print(F(","));
      Log.print(errores);
      Log.print(F(","));
      Log.print(omitidos);
      Log.print(F(","));
      if (precisionPct >= 0) Log.print(precisionPct, 1);
      Log.print(F(","));
      if (reaccionPromMs >= 0) Log.print(reaccionPromMs);
      Log.println();
    }
};

#endif
