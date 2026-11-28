"""Pruebas de rendimiento del módulo hce (HU-NF02, HU-13 y HU-16).

Se cargan 5 000 pacientes simulados y se mide el tiempo de respuesta de:
- la búsqueda de expedientes por DNI, apellido y n.º de historia (límite 2.0 s);
- el guardado de una atención completa (límite 1.0 s).
"""
import time
from datetime import time as hora

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from admision.models import Cita, Paciente
from seguridad.models import Usuario

from .models import Atencion, Cie10
from .tests import PARACETAMOL, datos_atencion, usuario

TOTAL_PACIENTES = 5000
LIMITE_BUSQUEDA = 2.0
LIMITE_GUARDADO = 1.0
APELLIDOS = ['Quispe', 'Mamani', 'Torres', 'Huamán', 'Flores', 'Rojas', 'Vargas', 'Castillo', 'Ramos', 'Mendoza']


class RendimientoHceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.medico = usuario('medico.rend', Usuario.MEDICO)
        for i in range(TOTAL_PACIENTES):
            Paciente(dni=f'{20000000 + i}', nombres=f'Paciente {i}',
                     apellido_paterno=APELLIDOS[i % 10], apellido_materno=APELLIDOS[(i // 10) % 10]).save()

    def setUp(self):
        self.client.force_login(self.medico)

    def medir(self, funcion):
        inicio = time.perf_counter()
        respuesta = funcion()
        return respuesta, time.perf_counter() - inicio

    def test_busqueda_menor_a_2_segundos(self):
        historia = Paciente.objects.order_by('pk').last().numero_historia
        for termino in ['20004999', 'Mendoza', historia]:
            with self.subTest(termino=termino):
                resp, segundos = self.medir(
                    lambda: self.client.get(reverse('api_buscar_expediente'), {'q': termino}))
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(resp.json()['resultados'])
                print(f'\n  Búsqueda "{termino}" entre {TOTAL_PACIENTES} pacientes: {segundos:.3f} s')
                self.assertLess(segundos, LIMITE_BUSQUEDA)

    def test_guardado_de_atencion_menor_a_1_segundo(self):
        paciente = Paciente.objects.order_by('pk').first()
        cita = Cita.objects.create(paciente=paciente, medico=self.medico, fecha=timezone.localdate(),
                                   hora=hora(9), estado=Cita.EN_ESPERA, motivo='Cefalea')
        datos = datos_atencion([Cie10.objects.get(codigo='G43.9')], [PARACETAMOL])
        resp, segundos = self.medir(lambda: self.client.post(reverse('nueva_atencion', args=[cita.pk]), datos))
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Atencion.objects.count(), 1)
        print(f'\n  Guardado de la atención completa: {segundos:.3f} s')
        self.assertLess(segundos, LIMITE_GUARDADO)
