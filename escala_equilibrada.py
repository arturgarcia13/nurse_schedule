"""Escala com noites distribuídas de forma equilibrada.

Extensão da atividade: usa o mesmo autômato de escala_enfermeiros.py e acrescenta um
objetivo. O modelo minimiza a diferença entre quem faz mais noites e quem faz menos.
"""

from ortools.sat.python import cp_model

from escala_enfermeiros import (
    COBERTURA,
    FOLGA,
    NOTURNO,
    NUM_DIAS,
    NUM_ENFERMEIROS,
    TURNOS,
    construir_automato,
    imprimir_escala,
)


def diferenca_de_noites(escala):
    """Noites de quem faz mais menos noites de quem faz menos."""
    noites = [linha.count(NOTURNO) for linha in escala]
    return max(noites) - min(noites)


def gerar_escala_equilibrada(
    num_enfermeiros=NUM_ENFERMEIROS,
    num_dias=NUM_DIAS,
    cobertura=COBERTURA,
    tempo_limite=60,
):
    """Devolve (escala, otimo). A escala é None se o problema é inviável."""
    modelo = cp_model.CpModel()
    enfermeiros, dias = range(num_enfermeiros), range(num_dias)

    turno = [[modelo.new_int_var(FOLGA, NOTURNO, "") for _ in dias] for _ in enfermeiros]
    x = [[[modelo.new_bool_var("") for _ in TURNOS] for _ in dias] for _ in enfermeiros]

    inicial, finais, transicoes, _ = construir_automato(num_dias)
    for e in enfermeiros:
        modelo.add_automaton(turno[e], inicial, finais, transicoes)
        for d in dias:
            modelo.add_exactly_one(x[e][d])
            modelo.add(turno[e][d] == sum(t * x[e][d][t] for t in TURNOS))
    for d in dias:
        for t, quantidade in cobertura.items():
            modelo.add(sum(x[e][d][t] for e in enfermeiros) == quantidade)

    noites = [sum(x[e][d][NOTURNO] for d in dias) for e in enfermeiros]
    maior = modelo.new_int_var(0, num_dias, "maior")
    menor = modelo.new_int_var(0, num_dias, "menor")
    for n in noites:
        modelo.add(n <= maior)
        modelo.add(n >= menor)
    # Os enfermeiros são iguais no modelo. Ordená-los por noites evita soluções repetidas.
    for a, b in zip(noites, noites[1:]):
        modelo.add(a >= b)
    modelo.minimize(maior - menor)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = tempo_limite
    solver.parameters.random_seed = 0
    solver.parameters.num_workers = 8
    status = solver.solve(modelo)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, False
    escala = [[solver.value(turno[e][d]) for d in dias] for e in enfermeiros]
    return escala, status == cp_model.OPTIMAL


def main():
    escala, otimo = gerar_escala_equilibrada()
    if escala is None:
        print("Não foi encontrada uma escala viável.")
        return
    imprimir_escala(escala)
    print(f"\nDiferença de noites: {diferenca_de_noites(escala)}", "(mínimo provado)" if otimo else "")


if __name__ == "__main__":
    main()
