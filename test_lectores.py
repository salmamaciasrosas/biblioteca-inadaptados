from lectores import necesita_firma_de_tutor


def test_lector_de_treinta_anios_no_necesita_firma_de_tutor():
    assert necesita_firma_de_tutor(30) is False


def test_lector_de_doce_anios_si_necesita_firma_de_tutor():
    assert necesita_firma_de_tutor(12) is True



def test_lector_de_dieciocho_anios_exactos_ya_no_necesita_firma_de_tutor():
    assert necesita_firma_de_tutor(18) is False