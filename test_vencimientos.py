from vencimientos import alerta_de_prestamo


def test_prestamo_ya_devuelto_no_tiene_alerta():
    assert alerta_de_prestamo(1, True) == "ninguna"


def test_prestamo_que_vence_en_diez_dias_es_aviso():
    assert alerta_de_prestamo(10, False) == "aviso"


def test_prestamo_que_vence_en_dos_dias_justos_es_urgente():
    assert alerta_de_prestamo(2, False) == "urgente"