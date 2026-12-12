#ifndef SALIDA_H
#define SALIDA_H

#include <Arduino.h>
#include "Config.h"

// Salida de TEXTO por serial (mensajes, resultados y línea DATA).
// Con MODO_PLOTTER = true se silencia, porque el Serial Plotter solo
// entiende líneas del tipo "nombre:valor" y los mensajes lo desordenan.
class SalidaTexto {
  public:
    template <typename T> void print(T valor) {
      if (!MODO_PLOTTER) Serial.print(valor);
    }
    template <typename T> void print(T valor, int decimales) {
      if (!MODO_PLOTTER) Serial.print(valor, decimales);
    }
    template <typename T> void println(T valor) {
      if (!MODO_PLOTTER) Serial.println(valor);
    }
    template <typename T> void println(T valor, int decimales) {
      if (!MODO_PLOTTER) Serial.println(valor, decimales);
    }
    void println() {
      if (!MODO_PLOTTER) Serial.println();
    }
};

SalidaTexto Log;

#endif
