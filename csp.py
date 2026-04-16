import copy
from collections import deque

"""
PARTE 1: MODELADO DEL PROBLEMA
------------------------------
(a) Variables: Cada una de las 81 celdas del tablero (i, j) donde 0 <= i, j <= 8.
(b) Dominios: Para celdas vacías, D = {1, 2, 3, 4, 5, 6, 7, 8, 9}. 
    Para celdas con número inicial, D = {valor_inicial}.
(c) Restricciones:
    - Fila: Cada número debe ser único en su fila.
    - Columna: Cada número debe ser único en su columna.
    - Bloque (3x3): Cada número debe ser único en su sub-cuadrícula de 3x3.
    Formalmente: AllDiff(filas), AllDiff(columnas), AllDiff(bloques).
"""

class SudokuCSP:
    def __init__(self, tablero):
        self.variables = [(r, c) for r in range(9) for c in range(9)]
        self.dominios = {}
        for r in range(9):
            for c in range(9):
                if tablero[r][c] != 0:
                    self.dominios[(r, c)] = [tablero[r][c]]
                else:
                    self.dominios[(r, c)] = list(range(1, 10))
        
        self.vecinos = {v: self._get_vecinos(v) for v in self.variables}
        self.llamadas_backtracking = 0

    def _get_vecinos(self, var):
        r, c = var
        v_list = set()
        for i in range(9):
            v_list.add((r, i)) # Fila
            v_list.add((i, c)) # Columna
        # Bloque 3x3
        br, bc = 3 * (r // 3), 3 * (c // 3)
        for i in range(br, br + 3):
            for j in range(bc, bc + 3):
                v_list.add((i, j))
        v_list.remove(var)
        return v_list

    # --- PARTE 4: BONUS AC-3 ---
    def ac3(self):
        cola = deque([(Xi, Xj) for Xi in self.variables for Xj in self.vecinos[Xi]])
        while cola:
            Xi, Xj = cola.popleft()
            if self._revisar(Xi, Xj):
                if not self.dominios[Xi]:
                    return False
                for Xk in self.vecinos[Xi]:
                    if Xk != Xj:
                        cola.append((Xk, Xi))
        return True

    def _revisar(self, Xi, Xj):
        eliminado = False
        for x in self.dominios[Xi][:]:
            # Si no hay valor en D[Xj] que sea distinto a x
            if all(x == y for y in self.dominios[Xj]):
                self.dominios[Xi].remove(x)
                eliminado = True
        return eliminado

    # --- PARTE 3: HEURÍSTICA MRV ---
    def obtener_mrv_variable(self, asignacion):
        no_asignadas = [v for v in self.variables if v not in asignacion]
        return min(no_asignadas, key=lambda v: len(self.dominios[v]))

    # --- PARTE 2: BACKTRACKING ---
    def backtrack(self, asignacion, usar_mrv=True):
        self.llamadas_backtracking += 1
        if len(asignacion) == len(self.variables):
            return asignacion

        # Selección de variable (MRV vs Simple)
        if usar_mrv:
            var = self.obtener_mrv_variable(asignacion)
        else:
            var = next(v for v in self.variables if v not in asignacion)

        for valor in self.dominios[var]:
            if self.es_consistente(var, valor, asignacion):
                asignacion[var] = valor
                resultado = self.backtrack(asignacion, usar_mrv)
                if resultado: return resultado
                del asignacion[var]
        return None

    def es_consistente(self, var, valor, asignacion):
        for vecino in self.vecinos[var]:
            if vecino in asignacion and asignacion[vecino] == valor:
                return False
        return True

def imprimir_sudoku(asignacion):
    for r in range(9):
        if r % 3 == 0 and r != 0: print("-" * 21)
        linea = ""
        for c in range(9):
            if c % 3 == 0 and c != 0: linea += "| "
            linea += str(asignacion.get((r, c), 0)) + " "
        print(linea)

# --- PRUEBA Y COMPARACIÓN ---
puzzle = [
    [5,3,0, 0,7,0, 0,0,0],
    [6,0,0, 1,9,5, 0,0,0],
    [0,9,8, 0,0,0, 0,6,0],
    [8,0,0, 0,6,0, 0,0,3],
    [4,0,0, 8,0,3, 0,0,1],
    [7,0,0, 0,2,0, 0,0,6],
    [0,6,0, 0,0,0, 2,8,0],
    [0,0,0, 4,1,9, 0,0,5],
    [0,0,0, 0,8,0, 0,7,9],
]

# 1. Sin MRV
csp_simple = SudokuCSP(puzzle)
csp_sinmrv = SudokuCSP(puzzle)
csp_sinmrv.backtrack({}, usar_mrv=False)
csp_simple.backtrack({})
print(f"Estado inicial del Sudoku:")
imprimir_sudoku({v: d[0] for v, d in csp_simple.dominios.items() if len(d) == 1})
print(f"\nLlamadas Backtracking (Con MRV): {csp_simple.llamadas_backtracking}")
print(f"Llamadas Backtracking (Sin MRV): {csp_sinmrv.llamadas_backtracking}")

# 2. Con MRV + AC-3
csp_mrv = SudokuCSP(puzzle)
print("\nAplicando AC-3 como preprocesamiento...")
csp_mrv.ac3()
resueltas_ac3 = sum(1 for v in csp_mrv.variables if len(csp_mrv.dominios[v]) == 1)
print(f"Celdas resueltas por AC-3: {resueltas_ac3}/81")

solucion = csp_mrv.backtrack({}, usar_mrv=True)
print(f"Llamadas Backtracking (Con MRV): {csp_mrv.llamadas_backtracking}")
print("\nSolución Final:")
imprimir_sudoku(solucion)