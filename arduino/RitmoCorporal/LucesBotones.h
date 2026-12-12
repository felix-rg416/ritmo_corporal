#ifndef LUCES_BOTONES_H
#define LUCES_BOTONES_H

#include <Arduino.h>
#include "Config.h"   // BOTON_ESTABLE_MS

class LucesBotones {
  private:
    const uint8_t* pinesLeds;
    const uint8_t* pinesBotones;
    uint8_t numElementos;

    unsigned long intervaloPasos;
    unsigned long ultimoTiempoPaso;

    bool* estadosBotonesAnteriores;   // estado ya aceptado (filtrado)
    bool* lecturasPrevias;            // última lectura cruda del pin
    unsigned long* cambioMs;          // cuándo cambió la lectura cruda
    bool* estadosLeds;

  public:
    LucesBotones(const uint8_t* leds, const uint8_t* botones, uint8_t cantidad, unsigned long duracionPasoMs = 800) {
      pinesLeds = leds;
      pinesBotones = botones;
      numElementos = cantidad;
      intervaloPasos = duracionPasoMs;
      ultimoTiempoPaso = 0;

      estadosBotonesAnteriores = new bool[numElementos];
      lecturasPrevias = new bool[numElementos];
      cambioMs = new unsigned long[numElementos];
      estadosLeds = new bool[numElementos];
    }

    ~LucesBotones() {
      delete[] estadosBotonesAnteriores;
      delete[] lecturasPrevias;
      delete[] cambioMs;
      delete[] estadosLeds;
    }

    void begin() {
      for (uint8_t i = 0; i < numElementos; i++) {
        pinMode(pinesLeds[i], OUTPUT);
        digitalWrite(pinesLeds[i], LOW);

        pinMode(pinesBotones[i], INPUT_PULLUP);
        estadosBotonesAnteriores[i] = HIGH;
        lecturasPrevias[i] = HIGH;
        cambioMs[i] = 0;
        estadosLeds[i] = false;
      }
    }

    void apagarTodos() {
      for (uint8_t i = 0; i < numElementos; i++) {
        estadosLeds[i] = false;
        digitalWrite(pinesLeds[i], LOW);
      }
    }

    void apagarLed(uint8_t indice) {
      if (indice < numElementos) {
        estadosLeds[indice] = false;
        digitalWrite(pinesLeds[indice], LOW);
      }
    }

    void encenderLed(uint8_t indice) {
      if (indice < numElementos) {
        estadosLeds[indice] = true;
        digitalWrite(pinesLeds[indice], HIGH);
      }
    }

    bool updatePatronLeds(unsigned long tiempoActual) {
      if (tiempoActual - ultimoTiempoPaso >= intervaloPasos) {
        ultimoTiempoPaso = tiempoActual;
        return true;
      }
      return false;
    }

    // Genera 1 o 2 LEDs evitando `evitarIndice` (si es >= 0 y < numElementos)
    void generarNuevoPatron(int evitarIndice = -1) {
      apagarTodos();
      if (numElementos == 0) return;

      // Construir lista de candidatos válidos para el primer LED
      uint8_t candidatos[16];
      uint8_t totalCandidatos = 0;
      uint8_t maxElem = (numElementos > 16) ? 16 : numElementos;

      for (uint8_t i = 0; i < maxElem; i++) {
        if ((int)i != evitarIndice && LED_ACTIVO[i]) {
          candidatos[totalCandidatos++] = i;
        }
      }

      if (totalCandidatos == 0) {
        for (uint8_t i = 0; i < maxElem; i++) {
          if (LED_ACTIVO[i]) candidatos[totalCandidatos++] = i;
        }
      }

      uint8_t primero = candidatos[random(0, totalCandidatos)];
      estadosLeds[primero] = true;
      digitalWrite(pinesLeds[primero], HIGH);

      uint8_t cantidadAEscoger = random(1, 3); // 1 o 2
      if (cantidadAEscoger == 2 && maxElem > 1) {
        uint8_t candidatos2[16];
        uint8_t totalCandidatos2 = 0;

        for (uint8_t i = 0; i < maxElem; i++) {
          if (i == primero || !LED_ACTIVO[i]) continue;
          // Si hay más de 2 elementos y un índice a evitar, tampoco lo incluimos en el segundo LED
          if (maxElem > 2 && (int)i == evitarIndice) continue;
          candidatos2[totalCandidatos2++] = i;
        }

        if (totalCandidatos2 > 0) {
          uint8_t segundo = candidatos2[random(0, totalCandidatos2)];
          estadosLeds[segundo] = true;
          digitalWrite(pinesLeds[segundo], HIGH);
        }
      }
    }

    // Devuelve el índice del botón que cambió (y si quedó presionado), o -1.
    // FILTRO ANTI-RUIDO: un cambio solo cuenta si la lectura se mantiene
    // estable BOTON_ESTABLE_MS (Config.h). Así el ruido eléctrico de cables
    // largos o sueltos no se lee como un apretón fantasma.
    int revisarBotones(bool &esPresionado) {
      unsigned long ahora = millis();
      for (uint8_t i = 0; i < numElementos; i++) {
        bool lectura = digitalRead(pinesBotones[i]);
        if (lectura != lecturasPrevias[i]) {      // cambió: empieza a contar
          lecturasPrevias[i] = lectura;
          cambioMs[i] = ahora;
          continue;
        }
        if (lectura != estadosBotonesAnteriores[i] && (ahora - cambioMs[i]) >= BOTON_ESTABLE_MS) {
          estadosBotonesAnteriores[i] = lectura;
          esPresionado = (lectura == LOW);
          return i;
        }
      }
      return -1;
    }

    uint8_t getCantidad() const { return numElementos; }
    bool getEstadoLed(uint8_t indice) const { return estadosLeds[indice]; }
};

#endif
