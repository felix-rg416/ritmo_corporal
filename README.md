# Ritmo Corporal

Proyecto de Taller de Visualización Interactiva · 2do semestre 2026 · Escuela de Diseño UDP

**Estudiantes:** Carla Pino · Félix Rodríguez · Belén Vélez

**Equipo docente:** Sergio Mora-Díaz · Guillermo Montecinos · Martín Ogueta


**¿En qué condición física se encuentra mi cuerpo actualmente con respecto a mis hábitos?**

Ritmo Corporal es una instalación interactiva de visualización de datos. A modo de videojuego, invita a las personas a tomar conciencia de su actividad física: contestan una encuesta sobre sus hábitos y hacen movimientos rítmicos y repetitivos presionando botones, mientras un sensor mide su frecuencia cardiaca.

Con esos datos se construye un **avatar**: una figura humana que representa a la persona. Al final, el avatar se compara con el de una *persona físicamente activa* y con el de todas las personas que han participado.

---

## Cómo funciona

La experiencia tiene dos fases y dura unos 3 minutos.

1. **Inicio.** La persona presiona cualquier botón y se pone el sensor de pulso en el lóbulo de la oreja.
2. **Fase 1 · Hábitos de salud.** Responde 9 preguntas de Sí / No con los botones. Mientras tanto se mide su pulso en reposo.
3. **Fase 2 · Control físico.** Durante 1 minuto, los botones se van encendiendo y hay que presionarlos lo más rápido posible. La figura se va llenando según el puntaje y se mide cómo sube la frecuencia cardiaca.
4. **Resultados.** Se muestra el avatar final, la comparación con una persona activa y visualizaciones de todo el grupo.
5. **Registro.** La figura y los datos se guardan (sin nombres) y la instalación vuelve a empezar.

```mermaid
flowchart TD
    A([Pantalla de inicio]) --> B[Presiona un botón<br/>y se pone el sensor]
    B --> C[Fase 1: encuesta de hábitos<br/>9 preguntas Sí / No]
    C --> D[Fase 2: juego de ritmo<br/>1 minuto presionando luces]
    D --> E[Resultados<br/>avatar y comparación]
    E --> F[(Registro)]
    F --> A

    S{{Sensor de pulso}} -.-> C
    S -.-> D
```

## El lenguaje del avatar

Cada dato se transforma en una parte de la figura:

| Parte de la figura | Dato | Lectura |
|---|---|---|
| **Forma de la cabeza** | Disposición al ejercicio | Triángulo = sí hay disposición · Cuadrado = no hay disposición |
| **Color del relleno** | Resultado de la encuesta | Verde = hábitos buenos · Amarillo = regulares · Rojo = malos |
| **Forma en el pecho** | Frecuencia cardiaca | Aumento paulatino o aumento abrupto |
| **Nivel de relleno** | Puntaje del juego de botones | Alto · Medio · Bajo |

## Qué datos se obtienen

- **Físicos:** frecuencia cardiaca y capacidad de presionar los botones a medida que aumenta la velocidad.
- **Psicocognitivos:** disposición al ejercicio y hábitos diarios.
- **Sociales:** comparación con las demás personas y con la recomendación de persona activa (150–300 min semanales de actividad moderada o 75–150 de actividad vigorosa).

## Tecnología

- **TouchDesigner:** interfaz, animaciones, figura y visualizaciones.
- **Arduino:** 4 botones con LED y sensor de pulso (librería *PulseSensorPlayground*).
- **Proyección** sobre una tabla de 122 × 205 cm con los botones montados.

## Referencias

- Instituto de Salud y Deportes, Universidad de Victoria, Australia (2021).
- Facultad de Ciencias del Deporte de Strasbourg, Francia.
- *Physical Activity Guidelines for Americans*, 2nd edition.
- Recomendaciones de salud de la Universidad de Chile y test SF-36.
