#ifndef CONFIG_H
#define CONFIG_H

#include <Arduino.h>

// ============================================================
//  CONFIG: todos los pines y valores editables en un solo lugar
// ============================================================

// ---------- PRUEBA SIN SENSOR ----------
// true  = NO hay sensor de pulso: se simulan latidos (reposo ~75 BPM; en el
//         juego suben poco a poco hasta ~140). Sirve para probar todo el flujo.
// false = usa el sensor de pulso real (dejar en false para la exhibición).
bool SIMULAR_PULSO = false;
// true  = SENSOR TOLERANTE: se usa el sensor real, pero si deja de detectar
//         latidos (más de SIN_LATIDO_MS) se rellena con pulso simulado, así la
//         medición nunca se pausa y la interacción no se detiene.
bool RELLENAR_SIN_SENAL = true;
const int BPM_SIM_REPOSO = 75;
const int BPM_SIM_JUEGO  = 140;

// ---------- Pines ----------
const int     PIN_PULSO    = 0;    // sensor de pulso (cable morado) en A0
const int     UMBRAL_SENAL = 480;  // umbral inicial del sensor de pulso

// true  = el umbral sigue solo a la señal (ver UmbralAuto.h).
// false = comportamiento original, con UMBRAL_SENAL fijo.
bool UMBRAL_AUTOMATICO = true;
const int AMPLITUD_MINIMA = 20;    // bajo esta amplitud (máx - mín) se considera señal plana

const uint8_t PIN_START    = 10;   // botón START / cancelar

const uint8_t NUM_BOTONES = 4;
const uint8_t PINES_LEDS[NUM_BOTONES]    = {6, 7, 8, 9};
const uint8_t PINES_BOTONES[NUM_BOTONES] = {2, 3, 4, 5};
// Botones que se usan en el JUEGO (false = ese LED nunca se enciende en el juego).
// Para volver a usar el botón 1: {true, true, true, true}
bool LED_ACTIVO[NUM_BOTONES] = {true, true, true, true};

// true  = la librería muestrea el sensor con interrupciones (lo normal).
// false = muestreo manual dentro del loop. Probar esto si al encender sale
//         "ERROR: pulseSensor.begin() falló" (algunas placas, como la UNO R4,
//         pueden no soportar las interrupciones de la librería).
#define USAR_INTERRUPCIONES_PULSO true

// true = mientras se espera START imprime el BPM del sensor cada segundo,
//        para comprobar que el sensor funciona antes de medir.
// false = en espera no sale nada por serial (el sensor sigue leyendo por debajo).
bool MOSTRAR_SENSOR_EN_ESPERA = false;

// true  = SERIAL PLOTTER: solo envía líneas "BPM:..,BPMLimite:.." para graficar
//         y silencia los mensajes de texto (no sirve con registrador_participantes.py).
// false = SERIAL MONITOR: mensajes, resultados y línea DATA (usar con el registrador).
bool MODO_PLOTTER = false;
unsigned long PLOTTER_CADA_MS = 100;   // cada cuánto se envía un punto al gráfico

// true = imprime una línea en cada latido detectado ("♥ latido  BPM: 72"),
//        como en el sketch original de prueba del sensor.
//        Solo durante las mediciones: en espera de START se silencia.
bool MOSTRAR_LATIDOS = true;

// Si pasan estos ms sin detectar un latido, se considera "sin señal" (BPM = 0)
unsigned long SIN_LATIDO_MS = 3000;

// ---------- BPM ----------
// Rango de BPM que se considera válido en ambas mediciones
int BPM_VALIDO_MIN = 60;
int BPM_VALIDO_MAX = 200;

// Rango esperado del BPM máximo de la segunda medición (EstadoJuego)
int BPM_MAX_JUEGO_MIN = 180;
int BPM_MAX_JUEGO_MAX = 200;

// ---------- Tiempos de la medición (en segundos) ----------
int DURACION_SEG     = 60;
int REPOSO_DESDE_SEG = 50;  // últimos 10 s: 50..59
int JUEGO_DESDE_SEG  = 10;  // ventana para contar superaciones
int JUEGO_HASTA_SEG  = 35;  // inclusive

// true  = cuenta cruces hacia arriba del límite (una subida sostenida = 1)
// false = cuenta cada segundo por encima del límite
bool CONTAR_CRUCES = false;

// ---------- Juego de ritmo ----------
unsigned long PASO_LENTO_MS  = 1600;  // duración de cada ronda de calentamiento
unsigned long PASO_NORMAL_MS = 800;   // duración de cada ronda normal
int           RONDAS_LENTAS  = 5;     // cuántas rondas iniciales son lentas
unsigned long ANTIREBOTE_MS  = 30;    // ignora rebotes de los botones
unsigned long BOTON_ESTABLE_MS = 40;  // un apretón cuenta si dura al menos esto (filtra ruido)

// Niveles del puntaje (0 a 100). Por debajo de PUNTAJE_MEDIO_MIN = BAJO.
int PUNTAJE_MEDIO_MIN     = 40;
int PUNTAJE_BUENO_MIN     = 65;
int PUNTAJE_EXCELENTE_MIN = 85;

// ---------- Botón START ----------
bool ACEPTAR_ENTER_SERIAL = true;  // ENTER por serial también cuenta como START
                                   // (lo usa registrador_participantes.py)

#endif
