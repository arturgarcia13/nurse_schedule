import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import escala_enfermeiros as modelo
import verificar
from escala_equilibrada import diferenca_de_noites, gerar_escala_equilibrada


@pytest.fixture(scope="module")
def equilibrada():
    return gerar_escala_equilibrada()


def test_escala_da_atividade_cumpre_todas_as_regras():
    assert verificar.checar_escala(modelo.gerar_escala()) == []


def test_escala_equilibrada_cumpre_todas_as_regras(equilibrada):
    assert verificar.checar_escala(equilibrada[0]) == []


def test_noites_equilibradas_ao_maximo(equilibrada):
    """São 28 noites para 8 pessoas. 28 não divide por 8, então a diferença mínima é 1."""
    escala, otimo = equilibrada
    assert otimo
    assert diferenca_de_noites(escala) == 1


def test_cobertura_impossivel_e_reconhecida():
    """3 + 3 pessoas por dia exigem 84 turnos, e a equipe só oferece 56."""
    demais = {modelo.DIURNO: 3, modelo.NOTURNO: 3}
    assert modelo.gerar_escala(cobertura=demais) is None
    assert gerar_escala_equilibrada(cobertura=demais) == (None, False)


def test_automato_equivale_as_regras_em_todas_as_sequencias():
    """Compara o autômato com o verificador nas 4.782.969 sequências de 14 dias."""
    aceitas, divergencias, _ = verificar.checar_automato()
    assert (aceitas, divergencias) == (8420, 0)
