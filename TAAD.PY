"""
Motor de Acoplamiento Afín-Disyuntivo (TAAD-IA) - Versión 1.0.4 (Auditoría Integral)
Validación completa del modelo físico-contable declarado: Candado Antiafinidad + Conservación + Doble Trazabilidad + Continuidad C->D.
Por el creador de la teoría José Gómez Miró — Creador de la Teoría del Acoplamiento Afín-Disyuntivo (TAAD).
Registro Safe Creative: #2612127917406.
"""

import math


def calcular_jaccard(conjunto_a: set, conjunto_b: set) -> float:
    """Calcula la distancia de Jaccard entre dos estados discretizados."""
    interseccion = len(conjunto_a.intersection(conjunto_b))
    union = len(conjunto_a.union(conjunto_b))
    return 1.0 - (interseccion / union) if union > 0 else 0.0


def discretizar_estado(a_asig_pool: float, b: float, c: float, d: float) -> set:
    """Convierte las asignaciones físicas del ciclo en etiquetas de estado discreto."""
    return {
        "A_impulso" if a_asig_pool > 35 else "A_latencia",
        "B_min" if b <= 32 else "B_alta",
        "C_alta" if c >= 15 else "C_baja",
        "D_alta" if d >= 15 else "D_baja",
    }


class MotorTAAD104:
    def __init__(self, ciclos: int = 10, capacidad_fisica_max: float = 100.0):
        if not isinstance(ciclos, int) or isinstance(ciclos, bool) or ciclos <= 0:
            raise ValueError("ciclos debe ser un entero positivo.")

        if (
            not isinstance(capacidad_fisica_max, (int, float))
            or isinstance(capacidad_fisica_max, bool)
            or not math.isfinite(capacidad_fisica_max)
            or capacidad_fisica_max <= 0
        ):
            raise ValueError("La capacidad física debe ser un número positivo y finito.")

        self.ciclos = ciclos
        self.capacidad_fisica_max = float(capacidad_fisica_max)
        self.reiniciar_estado()

    def reiniciar_estado(self):
        """Reinicia el estado físico y el libro mayor para simulaciones independientes."""
        self.retorno_recuperado_total = 0.0
        self.retorno_almacenado = 0.0
        self.retorno_reutilizado_total = 0.0
        self.pool_externo_total = 0.0
        self.buffer_c = 0.0
        self.acumulado_d = 0.0
        self.historial = []

    def transferir_buffer_c_d(self) -> float:
        """Transfiere físicamente la reserva de C hacia D sin duplicar unidades."""
        transferido = self.buffer_c
        self.acumulado_d += transferido
        self.buffer_c = 0.0
        return transferido

    def auditar_continuidad_inventario(self) -> bool:
        """Verifica el encadenamiento exacto de inventario de retorno ciclo a ciclo."""
        saldo_cierre_anterior = 0.0
        for registro in self.historial:
            s_inicio = registro["saldo_retorno_inicio"]
            s_cierre = registro["saldo_retorno_cierre"]
            r_usado = registro["retorno_usado"]
            r_recup = registro["retorno_recuperado"]

            if round(s_inicio, 6) != round(saldo_cierre_anterior, 6):
                return False
            if s_inicio < 0 or s_cierre < 0 or r_usado > s_inicio:
                return False
            if round(s_inicio - r_usado + r_recup, 6) != round(s_cierre, 6):
                return False

            saldo_cierre_anterior = s_cierre
        return True

    def auditar_transferencia_c_d(self) -> bool:
        """Verifica en sumas globales que las unidades transferidas desde C coincidan con las recibidas en D."""
        c_recibido = sum(x["c_total"] for x in self.historial)
        c_transferido = sum(x["c_transferido"] for x in self.historial)
        d_directo = sum(x["d_total"] for x in self.historial)

        return (
            round(c_recibido, 6) == round(c_transferido + self.buffer_c, 6)
            and round(d_directo + c_transferido, 6) == round(self.acumulado_d, 6)
        )

    def auditar_continuidad_c_d(self) -> bool:
        """Verifica ciclo a ciclo que C nunca transfiera más unidades de las disponibles y reconcilia el saldo de D."""
        saldo_c = 0.0
        d_acumulado = 0.0

        for registro in self.historial:
            saldo_c += registro["c_total"]
            transferido = registro["c_transferido"]

            if transferido < 0 or transferido > saldo_c:
                return False

            if registro["ciclo"] % 2 != 0 and transferido != 0:
                return False

            saldo_c -= transferido
            d_acumulado += registro["d_total"] + transferido

            if round(saldo_c, 6) < 0:
                return False

            if round(d_acumulado, 6) != round(registro["acumulado_d"], 6):
                return False

        return (
            round(saldo_c, 6) == round(self.buffer_c, 6)
            and round(d_acumulado, 6) == round(self.acumulado_d, 6)
        )

    def auditar_doble_trazabilidad(self) -> bool:
        """Reconcilia de forma independiente los registros del historial frente a los acumuladores y límites físicos."""
        retorno_generado_historial = sum(x["retorno_recuperado"] for x in self.historial)
        retorno_usado_historial = sum(x["retorno_usado"] for x in self.historial)
        pool_historial = sum(x["pool_usado"] for x in self.historial)

        retorno_trazabilidad_ok = (
            round(retorno_generado_historial, 6) == round(self.retorno_recuperado_total, 6)
            and round(retorno_usado_historial, 6) == round(self.retorno_reutilizado_total, 6)
            and round(self.retorno_recuperado_total - self.retorno_reutilizado_total, 6) == round(self.retorno_almacenado, 6)
        )
        pool_trazabilidad_ok = round(pool_historial, 6) == round(self.pool_externo_total, 6)
        flujo_historial_ok = all(
            round(x["pool_usado"] + x["retorno_usado"], 6) == round(x["flujo_fisico_total"], 6)
            and x["flujo_fisico_total"] <= self.capacidad_fisica_max
            for x in self.historial
        )

        return retorno_trazabilidad_ok and pool_trazabilidad_ok and flujo_historial_ok

    def auditar_conservacion_fisica(self) -> bool:
        """Verifica la conservación global del modelo físico-contable declarado."""
        entrada_externa = self.pool_externo_total
        consumo_neto_total = sum(x["a_consumo_neto"] + x["b_total"] for x in self.historial)
        reservas_finales = self.buffer_c + self.acumulado_d + self.retorno_almacenado
        return round(entrada_externa, 6) == round(consumo_neto_total + reservas_finales, 6)

    def ejecutar_simulacion(self) -> str:
        self.reiniciar_estado()
        estado_anterior = None
        proporcion_bc_anterior = None
        a_pool_anterior = 0.0

        print(f"{'Ciclo':<5} | {'Pool':<5} | {'S_Ini':<5} | {'Ret_In':<6} | {'Flujo':<5} | {'A(B/N)':<7} | {'B':<4} | {'C':<4} | {'D':<4} | {'C->D':<5} | {'d_J':<5} | {'D_Acum':<6}")
        print("-" * 106)

        for t in range(1, self.ciclos + 1):
            saldo_retorno_inicio = self.retorno_almacenado

            if t % 2 != 0:
                a_pool, a_ret = 40.0, 0.0
                b_pool, b_ret = 30.0, 0.0
                c_pool, c_ret = 15.0, 0.0
                d_pool, d_ret = 15.0, 0.0
            else:
                a_pool, a_ret = 25.0, 15.0
                b_pool, b_ret = 36.0, 0.0
                c_pool, c_ret = 4.0, 10.0
                d_pool, d_ret = 0.0, 10.0

            pool_usado = a_pool + b_pool + c_pool + d_pool
            retorno_usado = a_ret + b_ret + c_ret + d_ret
            flujo_fisico_total = pool_usado + retorno_usado

            if flujo_fisico_total > self.capacidad_fisica_max:
                return f"RECHAZADO en ciclo {t}: Capacidad física superada."
            if retorno_usado > saldo_retorno_inicio:
                return f"RECHAZADO en ciclo {t}: Inventario de retorno insuficiente."

            self.retorno_almacenado -= retorno_usado
            self.retorno_reutilizado_total += retorno_usado
            self.pool_externo_total += pool_usado

            a_bruto = a_pool + a_ret
            b_tot = b_pool + b_ret
            c_tot = c_pool + c_ret
            d_tot = d_pool + d_ret

            if round(a_bruto, 6) != 40.0:
                return f"RECHAZADO en ciclo {t}: Flujo operativo de A incumplido."
            if a_pool > 35 and a_pool_anterior > 35:
                return f"RECHAZADO en ciclo {t}: Saturación consecutiva en A."

            proporcion_bc = round(b_tot / c_tot, 4)
            estado_actual = discretizar_estado(a_pool, b_tot, c_tot, d_tot)
            d_jaccard = 1.0

            if estado_anterior is not None:
                if proporcion_bc == proporcion_bc_anterior:
                    return f"RECHAZADO en ciclo {t}: Estancamiento por proporción B/C repetida."
                d_jaccard = calcular_jaccard(estado_actual, estado_anterior)
                if d_jaccard < 0.50:
                    return f"RECHAZADO en ciclo {t}: Afinidad excesiva (d_J < 0.50)."

            if b_tot < 30 or min(a_bruto, b_tot, c_tot, d_tot) <= 0:
                return f"RECHAZADO en ciclo {t}: Caída de estabilidad en B o nodo en cero."

            retorno_recuperado = 0.0
            if a_pool >= 40:
                retorno_recuperado = max(0.0, 50.0 - (0.5 * b_tot))
                if retorno_recuperado > a_bruto:
                    return f"RECHAZADO en ciclo {t}: Violación física en recuperación de A."
                self.retorno_recuperado_total += retorno_recuperado
                self.retorno_almacenado += retorno_recuperado

            a_consumo_neto = a_bruto - retorno_recuperado
            saldo_retorno_cierre = self.retorno_almacenado

            self.buffer_c += c_tot
            self.acumulado_d += d_tot

            transferido_c_d = 0.0
            if t % 2 == 0:
                transferido_c_d = self.transferir_buffer_c_d()

            self.historial.append({
                "ciclo": t,
                "pool_usado": pool_usado,
                "saldo_retorno_inicio": saldo_retorno_inicio,
                "retorno_usado": retorno_usado,
                "retorno_recuperado": retorno_recuperado,
                "saldo_retorno_cierre": saldo_retorno_cierre,
                "flujo_fisico_total": flujo_fisico_total,
                "a_bruto": a_bruto,
                "a_consumo_neto": a_consumo_neto,
                "b_total": b_tot,
                "c_total": c_tot,
                "d_total": d_tot,
                "c_transferido": transferido_c_d,
                "d_jaccard": round(d_jaccard, 4),
                "acumulado_d": self.acumulado_d
            })

            print(f"{t:<5} | {pool_usado:<5.1f} | {saldo_retorno_inicio:<5.1f} | {retorno_usado:<6.1f} | {flujo_fisico_total:<5.1f} | {a_bruto:.0f}/{a_consumo_neto:<4.0f} | {b_tot:<4.0f} | {c_tot:<4.0f} | {d_tot:<4.0f} | {transferido_c_d:<5.1f} | {d_jaccard:<5.2f} | {self.acumulado_d:<6.1f}")

            estado_anterior = estado_actual
            proporcion_bc_anterior = proporcion_bc
            a_pool_anterior = a_pool

        print("-" * 106)
        continuidad_ok = self.auditar_continuidad_inventario()
        transferencia_ok = self.auditar_transferencia_c_d()
        continuidad_c_d_ok = self.auditar_continuidad_c_d()
        trazabilidad_ok = self.auditar_doble_trazabilidad()
        conservacion_ok = self.auditar_conservacion_fisica()
        a_neto_total = sum(x["a_consumo_neto"] for x in self.historial)
        b_neto_total = sum(x["b_total"] for x in self.historial)
        consumo_neto_global = a_neto_total + b_neto_total
        reservas_finales = self.buffer_c + self.acumulado_d + self.retorno_almacenado

        print(f"Entrada externa única (Pool): {self.pool_externo_total:.1f} | Masa interna recirculada: {self.retorno_reutilizado_total:.1f}")
        print(f"Consumo neto irreversible -> A_neto ({a_neto_total:.1f}) + B ({b_neto_total:.1f}) = {consumo_neto_global:.1f}")
        print(f"Reservas físicas finales -> D consolidado ({self.acumulado_d:.1f}) + C ({self.buffer_c:.1f}) + Retorno ({self.retorno_almacenado:.1f}) = {reservas_finales:.1f}")
        print(f"Conservación global ({self.pool_externo_total:.1f} == {consumo_neto_global + reservas_finales:.1f}): {'VERIFICADO' if conservacion_ok else 'FALLO'} | Transferencia y continuidad C->D: {'VERIFICADO' if (transferencia_ok and continuidad_c_d_ok) else 'FALLO'}")
        print(f"Continuidad retorno ciclo a ciclo: {'VERIFICADO' if continuidad_ok else 'FALLO'} | Reconciliación doble (Pool, Retorno y Flujo): {'VERIFICADO' if trazabilidad_ok else 'FALLO'}")

        if conservacion_ok and continuidad_ok and transferencia_ok and continuidad_c_d_ok and trazabilidad_ok and self.acumulado_d >= 120.0:
            return "DICTAMEN FINAL: VALIDACIÓN INTERNA SUPERADA (TAAD-IA 1.0.4: conservación, continuidad, transferencia C->D y trazabilidad verificadas)."
        return "DICTAMEN FINAL: RECHAZADO."


if __name__ == "__main__":
    motor = MotorTAAD104(ciclos=10, capacidad_fisica_max=100.0)
    print(motor.ejecutar_simulacion())
