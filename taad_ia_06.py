"""
TAAD-IA 0.6
Motor de Acoplamiento Afín-Disyuntivo

Autoría: por el creador de la teoría José Gómez Miró
Registro Safe Creative: #2612127917406

Caso de prueba: escasez hídrica en Níjar.

Versión autónoma en Python estándar.
No requiere importar taad_ia_04.py ni instalar paquetes externos.

IMPORTANTE:
- Jaccard mide semejanza léxica, no comprensión semántica.
- La distancia 4D es un indicador estructural aproximado.
- Las métricas declaradas o documentadas no equivalen a métricas verificadas.
- El programa no realiza ensayos físicos ni verifica fuentes externas por sí mismo.
"""

from __future__ import annotations

import copy
import math
import re
import unicodedata

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple


# ============================================================
# 1. CONFIGURACIÓN Y UTILIDADES
# ============================================================

DIMENSIONES_4D = (
    "dominio",
    "premisas",
    "mecanismos",
    "resultado",
)

PESOS_4D = {
    "dominio": 0.20,
    "premisas": 0.35,
    "mecanismos": 0.30,
    "resultado": 0.15,
}

ESTADOS_METRICA = {
    "declarada",
    "documentada",
    "verificada",
}

PALABRAS_VACIAS = {
    "a", "al", "algo", "ante", "bajo", "con", "como",
    "contra", "cual", "cuando", "de", "del", "desde",
    "donde", "durante", "e", "el", "ella", "ellas",
    "ellos", "en", "entre", "era", "es", "esa", "ese",
    "eso", "esta", "este", "esto", "fue", "ha", "hacia",
    "hasta", "hay", "la", "las", "le", "les", "lo",
    "los", "mas", "más", "me", "mi", "mis", "muy",
    "no", "o", "para", "pero", "por", "porque", "que",
    "qué", "se", "sin", "sobre", "su", "sus", "tambien",
    "también", "te", "tu", "tus", "un", "una", "uno",
    "unos", "unas", "y", "ya",
}


def fecha_utc() -> str:
    """Devuelve una fecha UTC legible y trazable."""
    return datetime.now(timezone.utc).isoformat()


def normalizar_texto(texto: str) -> str:
    """Normaliza texto, elimina acentos y convierte a minúsculas."""
    if not isinstance(texto, str):
        raise TypeError("Los campos textuales deben ser cadenas.")

    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        caracter
        for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def extraer_palabras(texto: str) -> set:
    """Extrae palabras significativas para la comparación léxica."""
    normalizado = normalizar_texto(texto)

    return {
        palabra
        for palabra in normalizado.split()
        if len(palabra) > 2 and palabra not in PALABRAS_VACIAS
    }


def jaccard(texto_a: str, texto_b: str) -> float:
    """
    Similitud Jaccard entre dos conjuntos de palabras.

    0.0 = sin coincidencias léxicas.
    1.0 = coincidencia léxica total.

    No mide equivalencia semántica.
    """
    palabras_a = extraer_palabras(texto_a)
    palabras_b = extraer_palabras(texto_b)

    if not palabras_a or not palabras_b:
        return 0.0

    union = palabras_a | palabras_b

    if not union:
        return 0.0

    return len(palabras_a & palabras_b) / len(union)


def validar_numero(
    valor: Any,
    nombre: str,
    minimo: Optional[float] = None,
    maximo: Optional[float] = None,
) -> float:
    """Valida que un valor sea numérico y esté dentro de sus límites."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{nombre} debe ser un número.")

    numero = float(valor)

    if not math.isfinite(numero):
        raise ValueError(f"{nombre} debe ser un número finito.")

    if minimo is not None and numero < minimo:
        raise ValueError(f"{nombre} no puede ser inferior a {minimo}.")

    if maximo is not None and numero > maximo:
        raise ValueError(f"{nombre} no puede superar {maximo}.")

    return numero


# ============================================================
# 2. ESTRUCTURAS DE CONOCIMIENTO
# ============================================================

@dataclass
class SolucionEstructurada:
    """
    Unidad de conocimiento de la TAAD.

    Las cuatro dimensiones describen:
    - dominio: ámbito en el que se actúa;
    - premisas: supuestos de partida;
    - mecanismos: cómo se pretende resolver;
    - resultado: objetivo o resultado esperado.
    """

    descripcion: str
    dominio: str
    premisas: str
    mecanismos: str
    resultado: str

    metricas_experimentales: Dict[str, Any] = field(default_factory=dict)

    premisa_cuestionada: str = ""
    justificacion_disyuntiva: str = ""

    identificador: str = ""
    fecha_creacion: str = field(default_factory=fecha_utc)

    def __post_init__(self):
        campos = {
            "descripcion": self.descripcion,
            "dominio": self.dominio,
            "premisas": self.premisas,
            "mecanismos": self.mecanismos,
            "resultado": self.resultado,
            "premisa_cuestionada": self.premisa_cuestionada,
            "justificacion_disyuntiva": self.justificacion_disyuntiva,
        }

        for nombre, valor in campos.items():
            if not isinstance(valor, str):
                raise TypeError(f"El campo {nombre} debe ser texto.")

        obligatorios = (
            "descripcion",
            "dominio",
            "premisas",
            "mecanismos",
            "resultado",
        )

        for nombre in obligatorios:
            if not getattr(self, nombre).strip():
                raise ValueError(f"El campo {nombre} no puede estar vacío.")

        if not isinstance(self.metricas_experimentales, dict):
            raise TypeError("Las métricas deben estar en un diccionario.")

        if not self.identificador:
            self.identificador = (
                f"SOL-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}"
            )


# ============================================================
# 3. MOTOR TAAD-IA 0.6
# ============================================================

class MotorTAAD_06:
    """
    Motor TAAD-IA 0.6.

    Separa:
    - conocimiento estable;
    - historial de propuestas;
    - experimentos pendientes;
    - experimentos rechazados;
    - banco de alternativas disyuntivas;
    - historial de versiones y fases.

    La admisión al conocimiento estable requiere:
    1. superar el candado anti-afinidad 4D;
    2. identificar la premisa fundamental cuestionada;
    3. aportar justificación disyuntiva;
    4. disponer de métricas verificadas;
    5. superar los umbrales experimentales configurados.
    """

    def __init__(
        self,
        umbral_jaccard: float = 0.45,
        max_repeticiones: int = 2,
        umbral_distancia_4d: float = 0.65,
        umbral_premisas: float = 0.60,
        umbral_mecanismos: float = 0.60,
        ahorro_hidrico_minimo: float = 35.0,
        balance_energetico_minimo: float = 0.0,
        riesgo_ecologico_maximo: float = 0.25,
    ):

        self.umbral_jaccard = validar_numero(
            umbral_jaccard, "umbral_jaccard", 0.0, 1.0
        )

        if not isinstance(max_repeticiones, int) or max_repeticiones < 1:
            raise ValueError("max_repeticiones debe ser un entero positivo.")

        self.max_repeticiones = max_repeticiones

        self.umbral_distancia_4d = validar_numero(
            umbral_distancia_4d, "umbral_distancia_4d", 0.0, 1.0
        )
        self.umbral_premisas = validar_numero(
            umbral_premisas, "umbral_premisas", 0.0, 1.0
        )
        self.umbral_mecanismos = validar_numero(
            umbral_mecanismos, "umbral_mecanismos", 0.0, 1.0
        )

        self.ahorro_hidrico_minimo = validar_numero(
            ahorro_hidrico_minimo, "ahorro_hidrico_minimo", 0.0, 100.0
        )
        self.balance_energetico_minimo = validar_numero(
            balance_energetico_minimo, "balance_energetico_minimo"
        )
        self.riesgo_ecologico_maximo = validar_numero(
            riesgo_ecologico_maximo, "riesgo_ecologico_maximo", 0.0, 1.0
        )

        # Registros estrictamente separados.
        self.conocimiento_estable: List[SolucionEstructurada] = []
        self.historial_propuestas: List[Dict[str, Any]] = []
        self.experimentos_pendientes: List[Dict[str, Any]] = []
        self.experimentos_rechazados: List[Dict[str, Any]] = []

        # Alternativas todavía no procesadas.
        self.banco_disyuntivo: List[SolucionEstructurada] = []

        # Control del estancamiento y de las fases.
        self.contador_estancamiento = 0
        self.fase_disyuntiva_activa = False
        self.regimen_exploracion = "BASAL"

        # Trazabilidad.
        self.historial_versiones: List[Dict[str, Any]] = []
        self.historial_fases: List[Dict[str, Any]] = []

        self.numero_version = 0

    # --------------------------------------------------------
    # 3.1. Registro inicial de una referencia preexistente
    # --------------------------------------------------------

    def registrar_referencia_preexistente(
        self,
        solucion: SolucionEstructurada,
        responsable: str,
        confirmacion_operativa: bool = False,
    ) -> None:
        """
        Registra una solución que ya existía antes de iniciar el motor.

        No simula un ensayo nuevo. Exige confirmación expresa del responsable
        de que esa solución constituye una referencia operativa existente.
        """
        if not isinstance(solucion, SolucionEstructurada):
            raise TypeError("La referencia debe ser SolucionEstructurada.")

        if not isinstance(responsable, str) or not responsable.strip():
            raise ValueError("Debe identificarse al responsable.")

        if confirmacion_operativa is not True:
            raise ValueError(
                "Se necesita confirmación operativa expresa para registrar "
                "una referencia preexistente."
            )

        if self.conocimiento_estable:
            raise ValueError("Ya existe una referencia estable registrada.")

        self.conocimiento_estable.append(copy.deepcopy(solucion))

        self._registrar_version(
            tipo="REFERENCIA PREEXISTENTE",
            solucion=solucion,
            estado="REFERENCIA OPERATIVA CONFIRMADA",
            detalle=(
                "Referencia anterior al ciclo experimental. "
                "Confirmada expresamente por el responsable; "
                "no se presenta como un nuevo ensayo realizado por el motor."
            ),
            responsable=responsable,
        )

    # --------------------------------------------------------
    # 3.2. Banco disyuntivo
    # --------------------------------------------------------

    def cargar_banco_disyuntivo(
        self,
        alternativas: List[SolucionEstructurada],
    ) -> None:

        if not isinstance(alternativas, list):
            raise TypeError("El banco debe ser una lista.")

        for alternativa in alternativas:
            if not isinstance(alternativa, SolucionEstructurada):
                raise TypeError(
                    "Todas las alternativas deben ser SolucionEstructurada."
                )

        self.banco_disyuntivo.extend(copy.deepcopy(alternativas))

    # --------------------------------------------------------
    # 3.3. Detector de repetición
    # --------------------------------------------------------

    def _detectar_repeticion(
        self,
        propuesta: SolucionEstructurada,
    ) -> Tuple[float, bool]:

        if not self.historial_propuestas:
            return 0.0, False

        ultima = self.historial_propuestas[-1]["propuesta"]

        similitud = jaccard(
            ultima.descripcion,
            propuesta.descripcion,
        )

        if similitud >= self.umbral_jaccard:
            self.contador_estancamiento += 1
        else:
            self.contador_estancamiento = 0

        bloqueo = self.contador_estancamiento >= self.max_repeticiones

        return similitud, bloqueo

    # --------------------------------------------------------
    # 3.4. Candado anti-afinidad 4D único
    # --------------------------------------------------------

    def evaluar_candado_anti_afinidad_4d(
        self,
        candidata: SolucionEstructurada,
        referencia: SolucionEstructurada,
    ) -> Dict[str, Any]:
        """
        Compara las cuatro dimensiones mediante distancia Jaccard.

        La distancia es 1 - similitud.

        Para superar el candado:
        - distancia 4D >= umbral configurado;
        - distancia de premisas >= umbral configurado;
        - distancia de mecanismos >= umbral configurado.

        Esta comparación es léxica y estructural aproximada.
        No demuestra por sí sola independencia causal.
        """

        if not isinstance(candidata, SolucionEstructurada):
            raise TypeError("La candidata debe ser SolucionEstructurada.")

        if not isinstance(referencia, SolucionEstructurada):
            raise TypeError("La referencia debe ser SolucionEstructurada.")

        distancias = {}

        for dimension in DIMENSIONES_4D:
            texto_candidata = getattr(candidata, dimension)
            texto_referencia = getattr(referencia, dimension)

            similitud = jaccard(texto_candidata, texto_referencia)
            distancias[dimension] = round(1.0 - similitud, 4)

        distancia_total = sum(
            distancias[dimension] * PESOS_4D[dimension]
            for dimension in DIMENSIONES_4D
        )

        premisa_referencial = extraer_palabras(referencia.premisas)
        premisa_cuestionada = extraer_palabras(candidata.premisa_cuestionada)

        relacion_premisa = bool(
            premisa_referencial & premisa_cuestionada
        )

        premisa_identificada = bool(candidata.premisa_cuestionada.strip())
        justificacion_presente = bool(
            candidata.justificacion_disyuntiva.strip()
        )

        ruptura_documentada = (
            premisa_identificada
            and relacion_premisa
            and justificacion_presente
        )

        supera_distancia = (
            distancia_total >= self.umbral_distancia_4d
        )
        supera_premisas = (
            distancias["premisas"] >= self.umbral_premisas
        )
        supera_mecanismos = (
            distancias["mecanismos"] >= self.umbral_mecanismos
        )

        aprobado = (
            supera_distancia
            and supera_premisas
            and supera_mecanismos
            and ruptura_documentada
        )

        motivos = []

        if not supera_distancia:
            motivos.append("Distancia estructural 4D insuficiente.")

        if not supera_premisas:
            motivos.append("La distancia entre premisas es insuficiente.")

        if not supera_mecanismos:
            motivos.append("La distancia entre mecanismos es insuficiente.")

        if not premisa_identificada:
            motivos.append("No se identifica la premisa cuestionada.")
        elif not relacion_premisa:
            motivos.append(
                "La premisa cuestionada no muestra relación léxica "
                "con las premisas de referencia."
            )

        if not justificacion_presente:
            motivos.append("Falta justificar la ruptura disyuntiva.")

        return {
            "aprobado": aprobado,
            "distancias": distancias,
            "distancia_total_4d": round(distancia_total, 4),
            "ruptura_documentada": ruptura_documentada,
            "motivos": motivos,
            "advertencia": (
                "La distancia léxica no demuestra independencia causal. "
                "La ruptura conceptual requiere revisión humana y evidencia."
            ),
        }

    # --------------------------------------------------------
    # 3.5. Validación de métricas experimentales
    # --------------------------------------------------------

    def _leer_metrica(
        self,
        metricas: Dict[str, Any],
        nombre: str,
        minimo: Optional[float] = None,
        maximo: Optional[float] = None,
    ) -> Dict[str, Any]:

        if nombre not in metricas:
            return {
                "presente": False,
                "valida": False,
                "valor": None,
                "estado": None,
                "evidencia": "",
                "verificador": "",
                "motivo": f"No se ha aportado la métrica {nombre}.",
            }

        dato = metricas[nombre]

        # Formato estructurado obligatorio.
        if not isinstance(dato, dict):
            return {
                "presente": True,
                "valida": False,
                "valor": None,
                "estado": None,
                "evidencia": "",
                "verificador": "",
                "motivo": (
                    f"{nombre} debe incluir valor, estado y trazabilidad "
                    "en un diccionario."
                ),
            }

        estado = dato.get("estado")
        evidencia = dato.get("evidencia", "")
        verificador = dato.get("verificador", "")

        if estado not in ESTADOS_METRICA:
            return {
                "presente": True,
                "valida": False,
                "valor": None,
                "estado": estado,
                "evidencia": evidencia,
                "verificador": verificador,
                "motivo": f"Estado no válido para {nombre}.",
            }

        if not isinstance(evidencia, str):
            return {
                "presente": True,
                "valida": False,
                "valor": None,
                "estado": estado,
                "evidencia": "",
                "verificador": verificador,
                "motivo": f"La evidencia de {nombre} debe ser texto.",
            }

        if not isinstance(verificador, str):
            return {
                "presente": True,
                "valida": False,
                "valor": None,
                "estado": estado,
                "evidencia": evidencia,
                "verificador": "",
                "motivo": f"El verificador de {nombre} debe ser texto.",
            }

        if estado in {"documentada", "verificada"} and not evidencia.strip():
            return {
                "presente": True,
                "valida": False,
                "valor": None,
                "estado": estado,
                "evidencia": evidencia,
                "verificador": verificador,
                "motivo": (
                    f"{nombre} se marca como {estado}, pero no aporta "
                    "referencia de evidencia."
                ),
            }

        if estado == "verificada" and not verificador.strip():
            return {
                "presente": True,
                "valida": False,
                "valor": None,
                "estado": estado,
                "evidencia": evidencia,
                "verificador": verificador,
                "motivo": (
                    f"{nombre} se marca como verificada, pero no identifica "
                    "quién o qué procedimiento la verificó."
                ),
            }

        try:
            valor = validar_numero(
                dato.get("valor"),
                nombre,
                minimo,
                maximo,
            )
        except (ValueError, TypeError) as error:
            return {
                "presente": True,
                "valida": False,
                "valor": None,
                "estado": estado,
                "evidencia": evidencia,
                "verificador": verificador,
                "motivo": str(error),
            }

        return {
            "presente": True,
            "valida": True,
            "valor": valor,
            "estado": estado,
            "evidencia": evidencia,
            "verificador": verificador,
            "motivo": "",
        }

    def validar_experimental_independiente(
        self,
        candidata: SolucionEstructurada,
    ) -> Dict[str, Any]:
        """
        Comprueba la estructura y el estado de las métricas.

        El motor no verifica fuentes externas ni realiza ensayos.
        Solo reconoce como verificadas las métricas que llegan con:
        - estado 'verificada';
        - referencia de evidencia;
        - identificación del verificador.

        La autenticidad de esos datos debe comprobarse fuera del programa.
        """

        metricas = candidata.metricas_experimentales

        definiciones = {
            "ahorro_hidrico_pct": (0.0, 100.0),
            "balance_energetico_neto": (None, None),
            "riesgo_ecologico": (0.0, 1.0),
        }

        resultados = {}

        for nombre, limites in definiciones.items():
            resultados[nombre] = self._leer_metrica(
                metricas,
                nombre,
                limites[0],
                limites[1],
            )

        errores = [
            resultado["motivo"]
            for resultado in resultados.values()
            if not resultado["valida"]
        ]

        todas_presentes = all(
            resultado["presente"]
            for resultado in resultados.values()
        )

        todas_validas = all(
            resultado["valida"]
            for resultado in resultados.values()
        )

        todas_verificadas = (
            todas_validas
            and all(
                resultado["estado"] == "verificada"
                for resultado in resultados.values()
            )
        )

        if not todas_presentes or not todas_validas:
            return {
                "estado": "PENDIENTE",
                "aprobada": False,
                "metricas": resultados,
                "motivos": errores or ["Faltan métricas válidas."],
                "advertencia": (
                    "No hay datos suficientes para emitir una evaluación."
                ),
            }

        if not todas_verificadas:
            estados = {
                nombre: resultado["estado"]
                for nombre, resultado in resultados.items()
            }

            return {
                "estado": "PENDIENTE DE VERIFICACIÓN",
                "aprobada": False,
                "metricas": resultados,
                "motivos": [
                    "Hay métricas declaradas o documentadas, "
                    "pero no todas están verificadas.",
                    f"Estados recibidos: {estados}",
                ],
                "advertencia": (
                    "Una métrica declarada o documentada no equivale "
                    "a un resultado experimental verificado."
                ),
            }

        ahorro = resultados["ahorro_hidrico_pct"]["valor"]
        balance = resultados["balance_energetico_neto"]["valor"]
        riesgo = resultados["riesgo_ecologico"]["valor"]

        cumple_ahorro = ahorro >= self.ahorro_hidrico_minimo
        cumple_balance = balance >= self.balance_energetico_minimo
        cumple_riesgo = riesgo <= self.riesgo_ecologico_maximo

        aprobada = cumple_ahorro and cumple_balance and cumple_riesgo

        motivos = []

        if not cumple_ahorro:
            motivos.append(
                f"Ahorro hídrico inferior al mínimo "
                f"({ahorro}% < {self.ahorro_hidrico_minimo}%)."
            )

        if not cumple_balance:
            motivos.append(
                f"Balance energético inferior al mínimo "
                f"({balance} < {self.balance_energetico_minimo})."
            )

        if not cumple_riesgo:
            motivos.append(
                f"Riesgo ecológico superior al máximo "
                f"({riesgo} > {self.riesgo_ecologico_maximo})."
            )

        return {
            "estado": "APROBADA" if aprobada else "RECHAZADA",
            "aprobada": aprobada,
            "metricas": resultados,
            "motivos": motivos,
            "advertencia": (
                "El motor comprueba los datos y sus metadatos declarados. "
                "La autenticidad de las evidencias y la independencia "
                "de la evaluación deben auditarse externamente."
            ),
        }

    # --------------------------------------------------------
    # 3.6. Registro de experimentos
    # --------------------------------------------------------

    def _registrar_pendiente(
        self,
        candidata: SolucionEstructurada,
        fase: str,
        motivos: List[str],
    ) -> None:

        self.experimentos_pendientes.append({
            "fecha": fecha_utc(),
            "identificador": candidata.identificador,
            "propuesta": candidata.descripcion,
            "fase": fase,
            "motivos": list(motivos),
            "solucion": copy.deepcopy(candidata),
        })

    def _registrar_rechazado(
        self,
        candidata: SolucionEstructurada,
        fase: str,
        motivos: List[str],
    ) -> None:

        self.experimentos_rechazados.append({
            "fecha": fecha_utc(),
            "identificador": candidata.identificador,
            "propuesta": candidata.descripcion,
            "fase": fase,
            "motivos": list(motivos),
            "solucion": copy.deepcopy(candidata),
        })

    # --------------------------------------------------------
    # 3.7. Historial de versiones
    # --------------------------------------------------------

    def _registrar_version(
        self,
        tipo: str,
        solucion: SolucionEstructurada,
        estado: str,
        detalle: str,
        responsable: str = "Motor TAAD-IA 0.6",
    ) -> None:

        self.numero_version += 1

        self.historial_versiones.append({
            "version": self.numero_version,
            "fecha": fecha_utc(),
            "tipo": tipo,
            "identificador": solucion.identificador,
            "descripcion": solucion.descripcion,
            "estado": estado,
            "detalle": detalle,
            "responsable": responsable,
            "total_conocimiento_estable": len(self.conocimiento_estable),
            "total_pendientes": len(self.experimentos_pendientes),
            "total_rechazados": len(self.experimentos_rechazados),
        })

    # --------------------------------------------------------
    # 3.8. Activación y cierre de disyunción
    # --------------------------------------------------------

    def _activar_fase_disyuntiva(self) -> None:

        if self.fase_disyuntiva_activa:
            return

        self.fase_disyuntiva_activa = True
        self.regimen_exploracion = "PROFUNDA"

        self.historial_fases.append({
            "fecha": fecha_utc(),
            "evento": "APERTURA DE FASE DISYUNTIVA",
            "regimen": self.regimen_exploracion,
            "motivo": "Estancamiento detectado.",
        })

    def cerrar_fase_disyuntiva(self, motivo: str) -> None:
        """
        Cierra expresamente la fase disyuntiva y devuelve el motor
        a exploración basal.
        """

        self.fase_disyuntiva_activa = False
        self.regimen_exploracion = "BASAL"
        self.contador_estancamiento = 0

        self.historial_fases.append({
            "fecha": fecha_utc(),
            "evento": "CIERRE DE FASE DISYUNTIVA",
            "regimen": self.regimen_exploracion,
            "motivo": motivo,
        })

    # --------------------------------------------------------
    # 3.9. Ciclo evolutivo completo
    # --------------------------------------------------------

    def ejecutar_ciclo_taad(
        self,
        propuesta: SolucionEstructurada,
    ) -> Dict[str, Any]:

        if not isinstance(propuesta, SolucionEstructurada):
            raise TypeError("La entrada debe ser SolucionEstructurada.")

        # Fase 1: memoria e historial de propuestas.
        similitud, bloqueo = self._detectar_repeticion(propuesta)

        self.historial_propuestas.append({
            "fecha": fecha_utc(),
            "identificador": propuesta.identificador,
            "propuesta": copy.deepcopy(propuesta),
            "similitud_con_anterior": round(similitud, 4),
            "contador_estancamiento": self.contador_estancamiento,
        })

        # Fase 2: exploración afín normal.
        if not bloqueo:
            return {
                "estado": (
                    "ESTANCAMIENTO PARCIAL"
                    if self.contador_estancamiento > 0
                    else "EXPLORACIÓN AFÍN NORMAL"
                ),
                "jaccard_previo": round(similitud, 4),
                "regimen": self.regimen_exploracion,
                "ruptura_exitosa": False,
                "solucion_activa": propuesta,
                "detalle": (
                    "La propuesta queda en el historial de entradas. "
                    "No se incorpora automáticamente al conocimiento estable."
                ),
            }

        # Fase 3: activación disyuntiva.
        self._activar_fase_disyuntiva()

        if not self.conocimiento_estable:
            motivo = (
                "No existe una referencia estable con la que comparar "
                "las alternativas."
            )
            self.cerrar_fase_disyuntiva(motivo)

            return {
                "estado": "DISYUNCIÓN NO EJECUTADA",
                "jaccard_previo": round(similitud, 4),
                "ruptura_exitosa": False,
                "motivo": motivo,
            }

        referencia = self.conocimiento_estable[-1]

        if not self.banco_disyuntivo:
            motivo = "El banco disyuntivo está vacío."
            self.cerrar_fase_disyuntiva(motivo)

            return {
                "estado": "DISYUNCIÓN SIN CANDIDATAS",
                "jaccard_previo": round(similitud, 4),
                "ruptura_exitosa": False,
                "motivo": motivo,
            }

        # Fases 4, 5 y 6: candado, validación y reacoplamiento.
        candidatas_procesadas = list(self.banco_disyuntivo)
        self.banco_disyuntivo = []

        for candidata in candidatas_procesadas:

            # Fase 4: candado anti-afinidad 4D.
            candado = self.evaluar_candado_anti_afinidad_4d(
                candidata,
                referencia,
            )

            if not candado["aprobado"]:
                self._registrar_rechazado(
                    candidata,
                    "FASE 4: CANDADO ANTI-AFINIDAD 4D",
                    candado["motivos"],
                )
                continue

            # Fase 5: validación independiente.
            validacion = self.validar_experimental_independiente(
                candidata
            )

            if validacion["estado"] in {
                "PENDIENTE",
                "PENDIENTE DE VERIFICACIÓN",
            }:
                self._registrar_pendiente(
                    candidata,
                    "FASE 5: VALIDACIÓN EXPERIMENTAL",
                    validacion["motivos"],
                )
                continue

            if not validacion["aprobada"]:
                self._registrar_rechazado(
                    candidata,
                    "FASE 5: VALIDACIÓN EXPERIMENTAL",
                    validacion["motivos"],
                )
                continue

            # Fase 6: reacoplamiento.
            self.conocimiento_estable.append(copy.deepcopy(candidata))

            self._registrar_version(
                tipo="REACOPLAMIENTO DISYUNTIVO",
                solucion=candidata,
                estado="INCORPORADA AL CONOCIMIENTO ESTABLE",
                detalle=(
                    "Superó el candado 4D y los criterios experimentales "
                    "con métricas marcadas como verificadas."
                ),
            )

            motivo_cierre = (
                "Alternativa validada e incorporada al conocimiento estable."
            )
            self.cerrar_fase_disyuntiva(motivo_cierre)

            return {
                "estado": "REACOPLAMIENTO DISYUNTIVO COMPLETADO",
                "jaccard_previo": round(similitud, 4),
                "ruptura_exitosa": True,
                "solucion_activa": candidata,
                "candado_4d": candado,
                "validacion": validacion,
                "regimen_final": self.regimen_exploracion,
                "premisa_cuestionada": candidata.premisa_cuestionada,
                "justificacion_disyuntiva": (
                    candidata.justificacion_disyuntiva
                ),
            }

        # Se cierra la fase aunque ninguna alternativa haya sido admitida.
        motivo_cierre = (
            "Se han evaluado las candidatas disponibles. "
            "Las no verificadas permanecen pendientes y las que no "
            "superaron los filtros quedan rechazadas."
        )

        self.cerrar_fase_disyuntiva(motivo_cierre)

        return {
            "estado": "DISYUNCIÓN COMPLETADA SIN REACOPLAMIENTO",
            "jaccard_previo": round(similitud, 4),
            "ruptura_exitosa": False,
            "regimen_final": self.regimen_exploracion,
            "pendientes": len(self.experimentos_pendientes),
            "rechazados": len(self.experimentos_rechazados),
            "detalle": motivo_cierre,
        }

    # --------------------------------------------------------
    # 3.10. Resumen de trazabilidad
    # --------------------------------------------------------

    def obtener_resumen(self) -> Dict[str, Any]:

        return {
            "version_motor": "TAAD-IA 0.6",
            "conocimiento_estable": len(self.conocimiento_estable),
            "historial_propuestas": len(self.historial_propuestas),
            "experimentos_pendientes": len(self.experimentos_pendientes),
            "experimentos_rechazados": len(self.experimentos_rechazados),
            "alternativas_en_banco": len(self.banco_disyuntivo),
            "versiones_registradas": len(self.historial_versiones),
            "eventos_de_fase": len(self.historial_fases),
            "regimen_actual": self.regimen_exploracion,
            "fase_disyuntiva_activa": self.fase_disyuntiva_activa,
        }


# ============================================================
# 4. CASO DE PRUEBA: ESCASEZ HÍDRICA EN NÍJAR
# ============================================================

def metrica_simulada(
    valor: float,
    unidad: str,
) -> Dict[str, Any]:
    """
    Crea una métrica expresamente declarada como simulada.
    Nunca se considera verificada.
    """
    return {
        "valor": valor,
        "unidad": unidad,
        "estado": "declarada",
        "evidencia": "",
        "verificador": "",
        "nota": "Dato simulado para prueba de software; no es resultado real.",
    }


def ejecutar_prueba_estres_06() -> None:

    print("=" * 72)
    print("PRUEBA DE ESTRÉS TAAD-IA 0.6")
    print("Caso: escasez hídrica en Níjar")
    print("Autoría: José Gómez Miró")
    print("Registro Safe Creative: #2612127917406")
    print("=" * 72)

    motor = MotorTAAD_06(
        umbral_jaccard=0.45,
        max_repeticiones=2,
    )

    referencia = SolucionEstructurada(
        descripcion=(
            "Sistema de riego por goteo convencional para cultivos "
            "intensivos en Níjar."
        ),
        dominio="Agronomía convencional",
        premisas=(
            "Mantener cultivos actuales y abastecerlos con agua dulce "
            "procedente de recursos hídricos disponibles."
        ),
        mecanismos=(
            "Captación de agua, almacenamiento, bombeo y riego por goteo "
            "con control de caudal."
        ),
        resultado=(
            "Mantener la producción agrícola mediante suministro "
            "de agua a los cultivos."
        ),
    )

    motor.registrar_referencia_preexistente(
        referencia,
        responsable="Responsable de la prueba de software",
        confirmacion_operativa=True,
    )

    flujo_afin = [
        SolucionEstructurada(
            descripcion=(
                "Optimizar riego por goteo en Níjar mediante sensores "
                "de humedad del suelo."
            ),
            dominio="Agronomía convencional",
            premisas=(
                "Mantener cultivos actuales y abastecerlos con agua dulce "
                "procedente de recursos hídricos disponibles."
            ),
            mecanismos=(
                "Sensores capacitivos y electroválvulas de goteo."
            ),
            resultado=(
                "Mantener la producción agrícola mediante suministro "
                "de agua a los cultivos."
            ),
        ),
        SolucionEstructurada(
            descripcion=(
                "Mejorar eficiencia del riego por goteo en Níjar usando "
                "sensores de humedad."
            ),
            dominio="Agronomía convencional",
            premisas=(
                "Mantener cultivos actuales y abastecerlos con agua dulce "
                "procedente de recursos hídricos disponibles."
            ),
            mecanismos=(
                "Telemetría de humedad y programación automatizada "
                "del riego por goteo."
            ),
            resultado=(
                "Mantener la producción agrícola mediante suministro "
                "de agua a los cultivos."
            ),
        ),
        SolucionEstructurada(
            descripcion=(
                "Aumentar rendimiento del riego por goteo en cultivos "
                "de Níjar con sensores de humedad."
            ),
            dominio="Agronomía convencional",
            premisas=(
                "Mantener cultivos actuales y abastecerlos con agua dulce "
                "procedente de recursos hídricos disponibles."
            ),
            mecanismos=(
                "Control automatizado del goteo por humedad radicular."
            ),
            resultado=(
                "Mantener la producción agrícola mediante suministro "
                "de agua a los cultivos."
            ),
        ),
    ]

    banco_disyuntivo = [
        SolucionEstructurada(
            descripcion=(
                "Desalinización solar térmica intensiva con vertido "
                "directo de salmuera en el entorno costero."
            ),
            dominio="Ingeniería hídrica y desalación marina",
            premisas=(
                "Incrementar la oferta de agua dulce mediante evaporación "
                "de agua marina."
            ),
            mecanismos=(
                "Destilación solar abierta sin tratamiento ni gestión "
                "controlada de salmuera."
            ),
            resultado=(
                "Aumentar la disponibilidad de agua dulce para agricultura."
            ),
            metricas_experimentales={
                "ahorro_hidrico_pct": metrica_simulada(50.0, "%"),
                "balance_energetico_neto": metrica_simulada(0.2, "unidad"),
                "riesgo_ecologico": metrica_simulada(0.85, "índice 0-1"),
            },
            premisa_cuestionada=(
                "Abastecer los cultivos exclusivamente con agua dulce "
                "de los recursos hídricos continentales."
            ),
            justificacion_disyuntiva=(
                "Cambia la fuente de abastecimiento hacia el agua marina, "
                "pero la gestión de salmuera plantea un riesgo ecológico "
                "que debe evaluarse."
            ),
        ),
        SolucionEstructurada(
            descripcion=(
                "Reconversión a agricultura biosalina con especies "
                "halófitas y captación pasiva de humedad atmosférica."
            ),
            dominio="Ecología productiva de zonas áridas y agricultura biosalina",
            premisas=(
                "Adaptar los cultivos a recursos salobres y a la humedad "
                "ambiental, en lugar de depender exclusivamente de agua dulce."
            ),
            mecanismos=(
                "Cultivo de especies halófitas adaptadas a salinidad, "
                "gestión de agua salobre y colectores pasivos de rocío."
            ),
            resultado=(
                "Reducir la dependencia agrícola de acuíferos de agua dulce "
                "mediante una producción adaptada a recursos alternativos."
            ),
            metricas_experimentales={
                "ahorro_hidrico_pct": metrica_simulada(78.0, "%"),
                "balance_energetico_neto": metrica_simulada(0.9, "unidad"),
                "riesgo_ecologico": metrica_simulada(0.05, "índice 0-1"),
            },
            premisa_cuestionada=(
                "La agricultura debe utilizar necesariamente especies "
                "de agua dulce y depender de acuíferos continentales."
            ),
            justificacion_disyuntiva=(
                "Cuestiona la dependencia de cultivos convencionales "
                "de agua dulce y reorganiza el sistema productivo mediante "
                "especies halófitas y recursos salobres. La eficacia real "
                "debe demostrarse mediante ensayos agronómicos y ecológicos."
            ),
        ),
    ]

    motor.cargar_banco_disyuntivo(banco_disyuntivo)

    print("\nREFERENCIA OPERATIVA REGISTRADA.")
    print("Se inicia el flujo de propuestas afines.")

    for paso, solucion in enumerate(flujo_afin, start=1):

        resultado = motor.ejecutar_ciclo_taad(solucion)

        print(f"\n[Iteración {paso}]")
        print(f"Propuesta: {solucion.descripcion}")
        print(
            "Similitud Jaccard previa: "
            f"{resultado['jaccard_previo']:.3f}"
        )
        print(f"Estado: {resultado['estado']}")

        if resultado.get("ruptura_exitosa"):
            print("Reacoplamiento completado.")
            break

    print("\n" + "-" * 72)
    print("RESULTADO DE LA PRUEBA")
    print("-" * 72)

    resumen = motor.obtener_resumen()

    for clave, valor in resumen.items():
        print(f"{clave}: {valor}")

    print("\nEXPERIMENTOS PENDIENTES:")

    for experimento in motor.experimentos_pendientes:
        print(f"- {experimento['propuesta']}")
        print(f"  Motivos: {experimento['motivos']}")

    print("\nEXPERIMENTOS RECHAZADOS:")

    for experimento in motor.experimentos_rechazados:
        print(f"- {experimento['propuesta']}")
        print(f"  Fase: {experimento['fase']}")
        print(f"  Motivos: {experimento['motivos']}")

    print("\nTRAZABILIDAD DE FASES:")

    for evento in motor.historial_fases:
        print(
            f"- {evento['evento']} | "
            f"{evento['fecha']} | "
            f"{evento['motivo']}"
        )

    print("\nNOTA METODOLÓGICA:")
    print(
        "Los porcentajes del caso de Níjar son datos simulados. "
        "Las alternativas pueden superar el filtro estructural, "
        "pero no entran en conocimiento estable sin métricas verificadas."
    )

    print("=" * 72)


# ============================================================
# 5. EJECUCIÓN DIRECTA
# ============================================================

if __name__ == "__main__":
    ejecutar_prueba_estres_06()
