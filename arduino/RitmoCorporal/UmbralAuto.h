#ifndef UMBRAL_AUTO_H
#define UMBRAL_AUTO_H

// Umbral automático: sigue el punto medio entre el mínimo y el máximo de la
// señal cruda de los últimos 2 a 3 segundos. Así, si la línea base se mueve
// (cambio de presión del dedo), el umbral se mueve con ella.
class UmbralAuto {
  private:
    static const int NUM_BLOQUES = 3;
    static const unsigned long BLOQUE_MS = 1000;

    int minimos[NUM_BLOQUES];
    int maximos[NUM_BLOQUES];
    int bloque = 0;
    unsigned long inicioBloqueMs = 0;
    int umbral;
    int amplitudMinima;

    void vaciarBloque(int i) {
      minimos[i] = 32767;
      maximos[i] = -1;
    }

  public:
    UmbralAuto(int umbralInicial, int amplitudMin) {
      umbral = umbralInicial;
      amplitudMinima = amplitudMin;
      for (int i = 0; i < NUM_BLOQUES; i++) vaciarBloque(i);
    }

    // Agrega una muestra y devuelve el umbral a usar
    int actualizar(int muestra, unsigned long ahoraMs) {
      if (ahoraMs - inicioBloqueMs >= BLOQUE_MS) {
        inicioBloqueMs = ahoraMs;
        bloque = (bloque + 1) % NUM_BLOQUES;
        vaciarBloque(bloque);
      }
      if (muestra < minimos[bloque]) minimos[bloque] = muestra;
      if (muestra > maximos[bloque]) maximos[bloque] = muestra;

      if (getAmplitud() >= amplitudMinima) {
        umbral = (getMinimo() + getMaximo()) / 2;
      } else {
        // Señal casi plana: se deja el umbral por encima, para que el ruido
        // no se cuente como latidos.
        umbral = getMaximo() + amplitudMinima;
      }
      return umbral;
    }

    int getMinimo() const {
      int m = 32767;
      for (int i = 0; i < NUM_BLOQUES; i++) if (minimos[i] < m) m = minimos[i];
      return m;
    }

    int getMaximo() const {
      int m = -1;
      for (int i = 0; i < NUM_BLOQUES; i++) if (maximos[i] > m) m = maximos[i];
      return m;
    }

    int getAmplitud() const { return getMaximo() - getMinimo(); }
    int getUmbral() const { return umbral; }
};

#endif
