#ifndef BOTON_INICIO_H
#define BOTON_INICIO_H

#include <Arduino.h>
#include "Config.h"

// LED pedido por TouchDesigner (encuesta): '0' apaga todos, '1'..'4'
// enciende solo ese LED. -1 = sin pedido. Lo aplica el .ino.
int8_t ledPedido = -1;

// Botón START físico (con pull-up interna: va entre el pin y GND).
// Si ACEPTAR_ENTER_SERIAL es true, un ENTER por serial cuenta igual.
class BotonInicio {
  private:
    uint8_t pin;
    bool estadoAnterior = HIGH;
    unsigned long ultimoCambioMs = 0;

  public:
    BotonInicio(uint8_t pinBoton) {
      pin = pinBoton;
    }

    void begin() {
      pinMode(pin, INPUT_PULLUP);
      estadoAnterior = digitalRead(pin);
    }

    // true UNA vez por cada pulsación (o ENTER)
    bool presionado() {
      bool evento = false;

      bool actual = digitalRead(pin);
      unsigned long ahora = millis();
      if (actual != estadoAnterior && (ahora - ultimoCambioMs) > ANTIREBOTE_MS) {
        ultimoCambioMs = ahora;
        estadoAnterior = actual;
        if (actual == LOW) evento = true;
      }

      // Se vacía siempre el buffer serial para que no se acumulen caracteres
      while (Serial.available() > 0) {
        char c = Serial.read();
        if (ACEPTAR_ENTER_SERIAL && (c == '\n' || c == '\r')) evento = true;
        else if (c >= '0' && c <= '4') ledPedido = c - '0';
      }

      return evento;
    }
};

#endif
