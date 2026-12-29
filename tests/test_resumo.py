from datetime import timedelta

import pytest

from tests.conftest import horario_valido
from tests.test_consultas import agendar
from datetime import date


def resumo(cliente, inicio, fim, **filtros):
    return cliente.get("/consultas/resumo", params=dict(inicio=inicio, fim=fim, **filtros))


@pytest.mark.parametrize("dias,esperado", [(-1, 422), (30, 200), (31, 422)])
def test_intervalo(cliente, dias, esperado):
    hoje = date.today()
    assert resumo(cliente, hoje, hoje + timedelta(days=dias)).status_code == esperado


def test_medico_desconhecido(cliente):
    assert resumo(cliente, date.today(), date.today(), medico_id=99).status_code == 404


def test_resumo_sem_dados_pessoais(cliente, paciente, medico):
    hora = horario_valido()
    dia = date.fromisoformat(hora[:10])
    consulta = agendar(cliente, paciente, medico, hora).json()
    cliente.patch(f"/consultas/{consulta['id']}/cancelar")
    assert agendar(cliente, paciente, medico, hora).status_code == 201
    assert resumo(cliente, dia, dia, medico_id=medico["id"]).json() == {
        "inicio": str(dia), "fim": str(dia), "medico_id": medico["id"],
        "total": 2, "por_status": {"agendada": 1, "cancelada": 1, "realizada": 0},
    }
    depois = dia + timedelta(days=1)
    assert resumo(cliente, depois, depois).json()["total"] == 0
    outro = cliente.post("/medicos", json={
        "nome": "Dra. Lia", "crm": "CRM-CE 90002",
        "especialidade_id": medico["especialidade"]["id"],
    }).json()
    assert resumo(cliente, dia, dia, medico_id=outro["id"]).json()["total"] == 0
