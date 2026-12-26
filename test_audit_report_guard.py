import unittest
from audit_report_guard import validar_informe_auditoria

class TestAuditReportGuard(unittest.TestCase):
    def test_esquema_auditoria_valido(self):
        informe = {'ok': True, 'objetivo': 'rel_00.zip', 'hallazgos': []}
        ok, errores = validar_informe_auditoria(informe)
        self.assertTrue(ok, errores)
        self.assertEqual(errores, [])

    def test_esquema_auditoria_faltantes_y_tipos(self):
        ok, errores = validar_informe_auditoria({})
        self.assertFalse(ok)
        self.assertIn('falta:ok', errores)
        self.assertIn('falta:objetivo', errores)
        self.assertIn('falta:hallazgos', errores)

        ok2, errores2 = validar_informe_auditoria({'ok': 'si', 'objetivo': '  ', 'hallazgos': {}})
        self.assertFalse(ok2)
        self.assertIn('tipo_ok_invalido', errores2)
        self.assertIn('objetivo_invalido', errores2)
        self.assertIn('hallazgos_no_lista', errores2)

    def test_esquema_auditoria_no_dict(self):
        ok, errores = validar_informe_auditoria('no-dict')
        self.assertFalse(ok)
        self.assertEqual(errores, ['informe_no_dict'])

if __name__ == '__main__':
    unittest.main()
