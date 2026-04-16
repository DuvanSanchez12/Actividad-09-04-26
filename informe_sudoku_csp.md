# Informe: Resolución de Sudoku como CSP

**Curso:** Inteligencia Artificial  
**Tema:** Búsqueda con Restricciones — Backtracking, MRV y AC-3

---

## 1. Modelado del Problema

El Sudoku se modela como un **Problema de Satisfacción de Restricciones (CSP)** con los siguientes componentes:

### Variables
Las 81 celdas del tablero 9×9, identificadas por su posición `(fila, columna)` donde `0 ≤ fila, columna ≤ 8`. Total: **81 variables**.

### Dominios
- **Celdas con valor inicial:** dominio fijo `D = {valor}` (tamaño 1).
- **Celdas vacías:** dominio inicial `D = {1, 2, 3, 4, 5, 6, 7, 8, 9}` (tamaño 9).

El puzzle de prueba tiene **51 celdas vacías** y 30 celdas prefijadas.

### Restricciones
Se aplica la restricción `AllDiff` en tres grupos:

| Restricción | Descripción |
|-------------|-------------|
| **Fila** | Los 9 valores de cada fila deben ser todos distintos |
| **Columna** | Los 9 valores de cada columna deben ser todos distintos |
| **Bloque 3×3** | Los 9 valores de cada sub-cuadrícula deben ser todos distintos |

Cada variable tiene exactamente **20 vecinos** (8 en su fila + 8 en su columna + 4 en su bloque, sin contar solapamientos).

---

## 2. Algoritmos Implementados

### 2.1 Backtracking Simple (sin MRV)
Selecciona variables en **orden fijo** (recorre las 81 celdas de izquierda a derecha, arriba a abajo). En cada celda vacía prueba los valores del 1 al 9, verificando consistencia con los vecinos ya asignados. Si ningún valor es consistente, retrocede.

### 2.2 Backtracking con MRV *(Minimum Remaining Values)*
Usa la heurística **MRV** para seleccionar siempre la variable con el **dominio más pequeño** (la celda con menos valores posibles). Esto reduce drásticamente la exploración al atacar primero las variables más restringidas.

```python
def obtener_mrv_variable(self, asignacion):
    no_asignadas = [v for v in self.variables if v not in asignacion]
    return min(no_asignadas, key=lambda v: len(self.dominios[v]))
```

### 2.3 AC-3 *(Arc Consistency 3)* — Preprocesamiento
Propaga restricciones **antes** de iniciar el backtracking. Para cada arco `(Xi, Xj)`, elimina del dominio de `Xi` los valores que no tienen soporte en el dominio de `Xj`. Si el dominio queda vacío, el problema es inviable.

---

## 3. Resultados Experimentales

Se ejecutaron tres configuraciones sobre el mismo puzzle estándar:

| Configuración | Llamadas a `backtrack()` | Reducción vs. Sin MRV |
|---|---|---|
| Sin MRV (orden fijo) | 14 740 820 | — |
| Con MRV | 4 239 | **99.97 %** |
| AC-3 + MRV | 82 | **99.9995 %** |

> **Celdas resueltas por AC-3 solo:** 81/81 — el preprocesamiento resolvió el puzzle por completo sin necesidad de backtracking significativo.

---

## 4. Análisis Comparativo

### Sin MRV
El backtracking simple genera un árbol de búsqueda enorme. Al intentar asignar celdas en orden fijo, frecuentemente llega a estados inviables muy tarde, lo que obliga a deshacer millones de decisiones. Los **14.7 millones de llamadas** reflejan esta exploración casi exhaustiva.

### Con MRV
La heurística MRV actúa como una poda inteligente: al priorizar las celdas más restringidas, detecta conflictos mucho antes en el árbol. El resultado es una reducción del **99.97 %** en el número de llamadas, pasando de ~14.7 M a solo **4 239 llamadas**.

### AC-3 + MRV
El preprocesamiento con AC-3 reduce los dominios propagando restricciones globalmente. Para este puzzle, AC-3 dejó cada celda con exactamente un valor posible, dejando al backtracking casi sin trabajo (**82 llamadas**, principalmente para verificar la solución final). Esta combinación es la más eficiente.

---

## 5. Conclusiones

- El **orden de selección de variables** tiene un impacto crítico en el rendimiento del backtracking; la diferencia entre orden fijo y MRV es de casi 4 órdenes de magnitud.
- La heurística **MRV sola** ya es suficiente para resolver el puzzle de forma práctica y eficiente.
- **AC-3 como preprocesamiento** elimina inconsistencias globales y puede, en puzzles bien definidos, resolver el problema antes de que el backtracking explore ninguna rama.
- La combinación **AC-3 + MRV** es la estrategia más robusta para Sudoku, acercándose al mínimo teórico de llamadas necesarias.
