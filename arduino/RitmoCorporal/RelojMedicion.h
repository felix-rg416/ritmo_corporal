#ifndef RELOJ_MEDICION_H
#define RELOJ_MEDICION_H

#include <Arduino.h>
#include "Salida.h"

// Reloj de una medición. Avanza solo mientras haya pulso (BPM > 0):
// con BPM = 0 se pausa y avisa por serial; al volver el pulso se reanuda
// sin sumar el tiempo que estuvo en pausa.
class RelojMedicion {
  private:
    unsigned long transcurridoMs = 0;
    unsigned long ultimoTickMs = 0;
    bool enPausa = false;
    int ultimoSegundo = -1;

  public:
    void iniciar() {
      transcurridoMs = 0;
      ultimoTickMs = millis();
      enPausa = false;
      ultimoSegundo = -1;
    }

    // Llamar en cada vuelta del loop con el BPM actual
    void actualizar(int bpm) {
      unsigned long ahora = millis();
      unsigned long dt = ahora - ultimoTickMs;
      ultimoTickMs = ahora;

      if (bpm == 0) {
        if (!enPausa) {
          enPausa = true;
          Log.println(F(">> Sin señal (BPM = 0): medición en pausa hasta detectar pulso..."));
        }
        return;
      }

      if (enPausa) {
        enPausa = false;
        Log.println(F(">> Pulso detectado: medición reanudada."));
        return;  // el tiempo en pausa no se suma
      }

      transcurridoMs += dt;
    }

    // true UNA sola vez por cada segundo nuevo (nunca estando en pausa)
    bool nuevoSegundo() {
      int s = segundo();
      if (!enPausa && s != ultimoSegundo) {
        ultimoSegundo = s;
        return true;
      }
      return false;
    }

    bool estaPausado() const { return enPausa; }
    unsigned long ms() const { return transcurridoMs; }
    int segundo() const { return (int)(transcurridoMs / 1000); }
    bool terminado(int duracionSeg) const { return segundo() >= duracionSeg; }
};

#endif
