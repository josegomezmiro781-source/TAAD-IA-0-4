"""
TAAD-IA 2.0.5 — Motor de Acoplamiento Afín-Disyuntivo (Benchmark 3-SAT y Validación Estructural)
Autoría: Por el creador de la teoría José Gómez Miró
Registro de Propiedad Intelectual: Safe Creative #2612127917406

Implementación autónoma en Python estándar.
Evalúa el detector de estancamiento (H), el candado anti-afinidad 4D (D_TAAD),
la conmutación de régimen dual (basal / disyuntivo profundo) y el benchmark 3-SAT.
"""

import random
import math
import time


class MotorTAAD:
    def __init__(self, dimension=4, umbral_estancamiento=0.85, semilla=42):
        self.dimension = dimension
        self.umbral_estancamiento = umbral_estancamiento
        self.rng = random.Random(semilla)
        self.regimen = "BASAL"
        self.historial = []

    def calcular_entropia_estancamiento(self, estado):
        """Detector de estancamiento H."""
        if not self.historial:
            return 0.0
        ultimo = self.historial[-1]
        coincidencias = sum(1 for a, b in zip(estado, ultimo) if a == b)
        return coincidencias / len(estado)

    def candado_anti_afinidad_4d(self, estado):
        """Candado anti-afinidad 4D (D_TAAD) para ruptura de simetría."""
        n = len(estado)
        nuevo_estado = list(estado)
        for i in range(0, n, self.dimension):
            bloque = nuevo_estado[i:i + self.dimension]
            if len(set(bloque)) == 1 and len(bloque) > 1:
                idx = self.rng.randrange(len(bloque))
                nuevo_estado[i + idx] = 1 - nuevo_estado[i + idx]
        return nuevo_estado

    def evaluar_clausulas(self, estado, clausulas):
        """Evalúa cuántas cláusulas 3-SAT se satisfacen."""
        satisfechas = 0
        for c in clausulas:
            for literal in c:
                var_idx = abs(literal) - 1
                val = estado[var_idx]
                if (literal > 0 and val == 1) or (literal < 0 and val == 0):
                    satisfechas += 1
                    break
        return satisfechas

    def conmutar_regimen(self, h_actual):
        """Conmutación entre régimen basal y disyuntivo profundo."""
        if h_actual >= self.umbral_estancamiento:
            self.regimen = "DISYUNTIVO_PROFUNDO"
        else:
            self.regimen = "BASAL"

    def paso_evolutivo(self, estado, clausulas):
        h = self.calcular_entropia_estancamiento(estado)
        self.conmutar_regimen(h)
        self.historial.append(list(estado))
        if len(self.historial) > 10:
            self.historial.pop(0)

        candidato = list(estado)
        if self.regimen == "DISYUNTIVO_PROFUNDO":
            candidato = self.candado_anti_afinidad_4d(candidato)
            idx = self.rng.randrange(len(candidato))
            candidato[idx] = 1 - candidato[idx]
        else:
            idx = self.rng.randrange(len(candidato))
            candidato[idx] = 1 - candidato[idx]
            if self.evaluar_clausulas(candidato, clausulas) < self.evaluar_clausulas(estado, clausulas):
                candidato = list(estado)

        return candidato


def generar_instancia_3sat(num_vars, ratio=4.26, semilla=42):
    rng = random.Random(semilla)
    num_clausulas = int(num_vars * ratio)
    clausulas = []
    for _ in range(num_clausulas):
        vars_elegidas = rng.sample(range(1, num_vars + 1), 3)
        clausula = [v if rng.random() > 0.5 else -v for v in vars_elegidas]
        clausulas.append(clausula)
    return clausulas


def ejecutar_benchmark(num_vars=50, max_ciclos=2000):
    inicio = time.time()
    clausulas = generar_instancia_3sat(num_vars)
    motor = MotorTAAD(dimension=4)
    estado = [motor.rng.randint(0, 1) for _ in range(num_vars)]
    mejor_score = motor.evaluar_clausulas(estado, clausulas)

    for ciclo in range(1, max_ciclos + 1):
        estado = motor.paso_evolutivo(estado, clausulas)
        score = motor.evaluar_clausulas(estado, clausulas)
        if score > mejor_score:
            mejor_score = score
        if mejor_score == len(clausulas):
            break

    duracion = time.time() - inicio
    print(f"TAAD-IA 2.0.5 | Variables: {num_vars} | Cláusulas: {len(clausulas)}")
    print(f"Satisfechas: {mejor_score}/{len(clausulas)} | Ciclos: {ciclo} | Tiempo: {duracion:.4f}s")


if __name__ == "__main__":
    ejecutar_benchmark()
    
