"""pipeline_cli_guard.py - Orquestador CLI para verificar, auditar y podar releases."""
import argparse
import json
import sys
from pathlib import Path
from schema_guard import validar_campos_json
from audit_report_guard import auditar_objetivo as generar_informe_auditoria
from prune_guard import podar_releases
from verify_zip_guard import verificar_zip_lote

def ejecutar_ciclo_release(
    zip_actual: str | Path,
    directorio_releases: str | Path,
    conservar: int = 3,
    aplicar_poda: bool = False,
    verificar_antes_de_podar: bool = True,
    prefijo: str = 'traza',
) -> dict[str, object]:
    ver = verificar_zip_lote(zip_actual, prefijo=prefijo)
    informe = generar_informe_auditoria(zip_actual, prefijo=prefijo)
    if not ver.get('ok'):
        return {
            'ok': False,
            'etapa': 'verificar_zip',
            'verificacion': ver,
            'auditoria': informe,
            'poda': None,
        }
    poda = podar_releases(
        directorio_releases,
        conservar=conservar,
        aplicar=aplicar_poda,
        verificar_integridad=verificar_antes_de_podar,
        prefijo=prefijo,
    )
    return {
        'ok': bool(poda.get('ok')),
        'etapa': 'completado' if poda.get('ok') else 'poda',
        'verificacion': ver,
        'auditoria': informe,
        'poda': poda,
    }

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='Verifica, audita y poda un ciclo de releases en un paso.')
    parser.add_argument('zip_actual', help='Ruta al paquete ZIP actual a validar')
    parser.add_argument('directorio_releases', help='Directorio con paquetes ZIP para retención')
    parser.add_argument('--conservar', type=int, default=3, help='Número de ZIPs a conservar (por defecto: 3)')
    parser.add_argument('--aplicar', action='store_true', help='Aplica el borrado en la poda')
    parser.add_argument('--sin-verificar-poda', action='store_true', help='Omite verificar ZIPs candidatos antes de podar')
    parser.add_argument('--prefijo', default='traza', help='Prefijo de archivos (por defecto: traza)')
    parser.add_argument('--validar-esquema', action='store_true', help='Valida el esquema JSON del informe antes de salir')
    parser.add_argument('--json', action='store_true', dest='como_json', help='Imprime el informe en JSON')
    args = parser.parse_args(argv)
    res = ejecutar_ciclo_release(
        args.zip_actual,
        args.directorio_releases,
        conservar=args.conservar,
        aplicar_poda=args.aplicar,
        verificar_antes_de_podar=not args.sin_verificar_poda,
        prefijo=args.prefijo,
    )
    esquema_ok = True
    if args.validar_esquema:
        esquema_ok, errores_esquema = validar_informe_ciclo(res)
        res['esquema_ok'] = esquema_ok
        res['errores_esquema'] = errores_esquema
    if args.como_json:
        print(json.dumps(res, ensure_ascii=False))
    else:
        estado = 'OK' if (res.get('ok') and esquema_ok) else 'FALLO'
        print(f"{estado}: etapa={res.get('etapa')} esquema_ok={esquema_ok}")
    return 0 if (res.get('ok') and esquema_ok) else 1

if __name__ == '__main__':
    sys.exit(main())

CAMPOS_OBLIGATORIOS_CICLO = ('ok', 'etapa', 'verificacion', 'auditoria', 'poda')

def validar_informe_ciclo(informe: object) -> tuple[bool, list[str]]:
    if not isinstance(informe, dict):
        return False, ['informe_no_dict']
    faltantes = [c for c in CAMPOS_OBLIGATORIOS_CICLO if c not in informe]
    if faltantes:
        return False, [f'falta:{c}' for c in faltantes]
    errores: list[str] = []
    if not isinstance(informe.get('ok'), bool):
        errores.append('tipo_ok_invalido')
    if not isinstance(informe.get('etapa'), str) or not informe['etapa']:
        errores.append('etapa_invalida')
    for clave in ('verificacion', 'auditoria'):
        if not isinstance(informe.get(clave), dict):
            errores.append(f'{clave}_no_dict')
    poda = informe.get('poda')
    if informe.get('etapa') == 'verificar_zip':
        if poda is not None:
            errores.append('poda_debe_ser_none')
    elif not isinstance(poda, dict):
        errores.append('poda_no_dict')
    return len(errores) == 0, errores

def validar_payload_cli(payload: object, obligatorios: tuple[str, ...] = ()) -> tuple[bool, list[str]]:
    if obligatorios:
        return validar_campos_json(payload, obligatorios)
    return (isinstance(payload, dict), [] if isinstance(payload, dict) else ['payload_no_dict'])
