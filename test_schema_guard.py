import unittest
from schema_guard import validar_campos_json

class TestSchemaGuard(unittest.TestCase):
    def test_valido(self):
        ok, errs = validar_campos_json(
            {'ok': True, 'etapa': 'cierre'},
            ('ok', 'etapa'),
            {'ok': bool, 'etapa': str},
        )
        self.assertTrue(ok)
        self.assertEqual(errs, [])

    def test_faltantes_y_tipos(self):
        ok, errs = validar_campos_json({'ok': '1'}, ('ok', 'etapa'), {'ok': bool})
        self.assertFalse(ok)
        self.assertIn('falta:etapa', errs)
        self.assertIn('tipo_ok_invalido', errs)

if __name__ == '__main__':
    unittest.main()
