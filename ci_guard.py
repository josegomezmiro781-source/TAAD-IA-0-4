"""ci_guard.py - Ejecutor de suite y comprobación de limpieza para CI."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

def ejecutar_ci(directorio: str | Path, patron: str = 'test_*_guard.py') -> dict[str, object]:
    base = Path(directorio)
    if not base.is_dir():
        return {'ok': False, 'error': 'NO_EXISTE', 'directorio': str(base), 'pruebas': 0}
    env = dict(os.environ, PYTHONPATH=str(base), PYTHONDONTWRITEBYTECODE='1')
    proc = subprocess.run(
        [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', str(base), '-t', str(base), '-p', patron],
        cwd=base,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    salida = (proc.stdout or '') + (proc.stderr or '')
    match = re.search(r'Ran (\d+) tests?', salida)
    pruebas = int(match.group(1)) if match else 0
    residuos = sorted(
        p.name for p in base.iterdir()
        if p.name.endswith(('.orig', '.rej', '.tmp', '.bak'))
    )
    ok = (proc.returncode == 0) and (pruebas > 0) and (not residuos)
    return {
        'ok': ok,
        'rc': proc.returncode,
        'pruebas': pruebas,
        'residuos': residuos,
        'directorio': str(base),
    }

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Ejecuta la suite de pruebas y verifica residuos en el repo.')
    parser.add_argument('directorio', nargs='?', default='.', help='Directorio del repositorio')
    parser.add_argument('--patron', default='test_*_guard.py', help='Patrón de tests (por defecto: test_*_guard.py)')
    parser.add_argument('--json', action='store_true', dest='como_json', help='Imprime el resultado en JSON')
    args = parser.parse_args(argv)
    res = ejecutar_ci(args.directorio, patron=args.patron)
    if args.como_json:
        print(json.dumps(res, ensure_ascii=False))
    else:
        estado = 'OK' if res['ok'] else 'FALLO'
        print(f"{estado}: pruebas={res['pruebas']} residuos={len(res.get('residuos', []))}")
    return 0 if res['ok'] else 1

if __name__ == '__main__':
    sys.exit(main())
# --- TAAD v0.5.2: helpers seguros para JSON y rutas ---
import json as _json
from pathlib import Path as _Path

def validar_campos_json_seguro(ruta_json, campos_requeridos=()):
    """Lee y valida un JSON sin reventar con JSONDecodeError ni rutas inválidas."""
    p = _Path(ruta_json)
    if not p.exists() or not p.is_file():
        return False, f"JSON no encontrado: {p}"
    try:
        raw = p.read_text(encoding="utf-8")
    except OSError as exc:
        return False, f"Error leyendo JSON ({p}): {exc}"
    if not raw.strip():
        return False, f"JSON vacío: {p}"
    try:
        data = _json.loads(raw)
    except _json.JSONDecodeError as exc:
        return False, f"JSON malformado en {p}: {exc.msg} (línea {exc.lineno})"
    if not isinstance(data, dict):
        return False, f"JSON raíz no es objeto en {p}"
    faltan = [c for c in campos_requeridos if c not in data]
    if faltan:
        return False, f"Faltan campos en {p}: {', '.join(faltan)}"
    return True, data

def validar_ruta_objetivo(ruta_obj):
    """Comprueba que el directorio o archivo objetivo existe antes de escanear."""
    p = _Path(ruta_obj)
    if not p.exists():
        return False, f"Ruta inexistente: {p}"
    return True, p
# --- TAAD v0.5.3: BOM, limite de tamano y comprobacion de enlace ---
import json as _json
from pathlib import Path as _Path

def validar_json_robusto(ruta_json, max_bytes=1_048_576, campos_requeridos=()):
    """Valida JSON UTF-8 (con o sin BOM) y tamano maximo sin reventar."""
    p = _Path(ruta_json)
    if p.is_symlink() and not p.exists():
        return False, f"Enlace simbolico roto: {p}"
    if not p.exists() or not p.is_file():
        return False, f"JSON no encontrado: {p}"
    try:
        size = p.stat().st_size
    except OSError as exc:
        return False, f"Error leyendo metadatos ({p}): {exc}"
    if size > max_bytes:
        return False, f"JSON excede limite ({size} > {max_bytes} bytes): {p}"
    try:
        raw = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return False, f"Error decodificando JSON ({p}): {exc}"
    if not raw.strip():
        return False, f"JSON vacio: {p}"
    try:
        data = _json.loads(raw)
    except _json.JSONDecodeError as exc:
        return False, f"JSON malformado en {p}: {exc.msg} (linea {exc.lineno})"
    if not isinstance(data, dict):
        return False, f"JSON raiz no es objeto en {p}"
    faltan = [c for c in campos_requeridos if c not in data]
    if faltan:
        return False, f"Faltan campos en {p}: {', '.join(faltan)}"
    return True, data
# --- TAAD v0.5.4: resolucion canonica y contencion de ruta ---
from pathlib import Path as _Path

def validar_ruta_contenida(ruta_objetivo, base_dir):
    """Comprueba que ruta_objetivo resuelta permanece dentro de base_dir."""
    base = _Path(base_dir).resolve()
    objetivo = _Path(ruta_objetivo).resolve()
    try:
        objetivo.relative_to(base)
    except ValueError:
        return False, f"Ruta fuera de base ({base}): {objetivo}"
    if not objetivo.exists():
        return False, f"Ruta inexistente tras resolver: {objetivo}"
    return True, objetivo
# --- TAAD v0.5.5: validacion de tipos minima en diccionario ---
def validar_json_esquema_minimo(datos, esquema_tipos):
    """Comprueba que datos es dict y cada clave cumple el tipo esperado."""
    if not isinstance(datos, dict):
        return False, "Payload no es un objeto JSON"
    for clave, tipo_esperado in esquema_tipos.items():
        if clave not in datos:
            return False, f"Falta clave requerida: {clave}"
        valor = datos[clave]
        if isinstance(valor, bool) and tipo_esperado is not bool:
            return False, f"Tipo incompatible en {clave}: bool no permitido"
        if not isinstance(valor, tipo_esperado):
            return False, f"Tipo incompatible en {clave}: esperado {tipo_esperado}"
    return True, datos
# --- TAAD v0.5.6: limites de profundidad y nodos en estructura JSON ---
def validar_json_limites_estructura(datos, max_profundidad=8, max_nodos=500):
    """Comprueba profundidad maxima y numero de nodos en estructuras JSON."""
    nodos = 0
    pila = [(datos, 0)]
    while pila:
        actual, prof = pila.pop()
        if prof > max_profundidad:
            return False, f"Profundidad excedida ({prof} > {max_profundidad})"
        nodos += 1
        if nodos > max_nodos:
            return False, f"Numero de nodos excedido ({nodos} > {max_nodos})"
        if isinstance(actual, dict):
            for v in actual.values():
                pila.append((v, prof + 1))
        elif isinstance(actual, list):
            for v in actual:
                pila.append((v, prof + 1))
    return True, {"nodos": nodos, "profundidad_max_permitida": max_profundidad}
# --- TAAD v0.5.7: limite de tamano en bytes para payloads JSON ---
def validar_json_tamano_bytes(payload, max_bytes=65536):
    """Comprueba que el payload en bytes/str no excede max_bytes."""
    if isinstance(payload, bytes):
        size = len(payload)
    elif isinstance(payload, str):
        size = len(payload.encode("utf-8"))
    else:
        return False, "Payload no es bytes ni str"
    if size == 0:
        return False, "Payload vacio"
    if size > max_bytes:
        return False, f"Tamano excedido ({size} > {max_bytes} bytes)"
    return True, size
# --- TAAD v0.5.8: lista blanca de claves en objeto JSON ---
def validar_json_claves_permitidas(datos, claves_permitidas):
    """Comprueba que datos es dict y no contiene claves fuera de la lista blanca."""
    if not isinstance(datos, dict):
        return False, "Payload no es un objeto JSON"
    permitidas = set(claves_permitidas)
    extras = sorted(set(datos.keys()) - permitidas)
    if extras:
        return False, f"Claves no permitidas: {', '.join(extras)}"
    return True, sorted(datos.keys())
# --- TAAD v0.5.9: claves requeridas en objeto JSON ---
def validar_json_claves_requeridas(datos, claves_requeridas):
    """Comprueba que datos es dict y contiene todas las claves obligatorias."""
    if not isinstance(datos, dict):
        return False, "Payload no es un objeto JSON"
    requeridas = set(claves_requeridas)
    faltan = sorted(requeridas - set(datos.keys()))
    if faltan:
        return False, f"Faltan claves requeridas: {', '.join(faltan)}"
    return True, sorted(requeridas)
# --- TAAD v0.6.0: guarda combinada de esquema JSON ---
def validar_json_esquema_combinado(
    payload,
    claves_requeridas=(),
    claves_permitidas=None,
    max_bytes=65536,
    max_profundidad=8,
    max_nodos=500,
):
    """Valida tamano, parseo JSON si aplica, estructura, requeridas y permitidas."""
    import json

    if isinstance(payload, (bytes, str)):
        ok, info = validar_json_tamano_bytes(payload, max_bytes=max_bytes)
        if not ok:
            return False, info
        texto = payload.decode("utf-8") if isinstance(payload, bytes) else payload
        try:
            datos = json.loads(texto)
        except Exception as exc:
            return False, f"JSON invalido: {exc}"
    else:
        datos = payload

    ok, info = validar_json_limites_estructura(
        datos, max_profundidad=max_profundidad, max_nodos=max_nodos
    )
    if not ok:
        return False, info

    if claves_requeridas:
        ok, info = validar_json_claves_requeridas(datos, claves_requeridas)
        if not ok:
            return False, info

    if claves_permitidas is not None:
        ok, info = validar_json_claves_permitidas(datos, claves_permitidas)
        if not ok:
            return False, info

    return True, {"nodos": info if isinstance(info, int) else len(info), "validado": "v0.6.0"}
