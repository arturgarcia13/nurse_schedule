# Escala de enfermeiros com programação por restrições

[![testes](https://github.com/arturgarcia13/nurse_schedule/actions/workflows/testes.yml/badge.svg)](https://github.com/arturgarcia13/nurse_schedule/actions/workflows/testes.yml)

Programa em Python e Google OR-Tools que monta a escala de 8 enfermeiros em 14 dias, com regras de descanso e cobertura diária. Uma segunda versão também distribui as noites de forma equilibrada.

![Duas escalas: a primeira cumpre só as regras, e a segunda equilibra as noites](docs/escalas.png)

*In English: a nurse rostering solver with OR-Tools CP-SAT. Work rules are encoded as a finite automaton and checked against all 4.8 million possible sequences.*

## O problema

Cada dia precisa de 2 pessoas no turno diurno e 2 no noturno. Cada enfermeiro segue sete regras:

1. Um turno por dia, no máximo.
2. Até 7 dias de trabalho em 14.
3. Até 4 dias seguidos de trabalho.
4. Nenhum dia de trabalho isolado entre folgas.
5. Até 3 noites seguidas.
6. Nenhum turno diurno logo depois de um noturno.
7. Pelo menos um fim de semana livre.

A conta é justa: são 56 turnos para preencher, e a equipe oferece no máximo 56. Um erro em uma linha quebra a escala inteira.

## Resultados

| | Só as regras | Equilibrada |
|---|---:|---:|
| Noites de quem faz mais | 7 | 4 |
| Noites de quem faz menos | 0 | 3 |
| Diferença | 7 | **1, mínimo provado** |
| Tempo | cerca de 4 s | cerca de 6 s |

A diferença zero é impossível, porque 28 noites não se dividem igualmente entre 8 pessoas. Os tempos são de uma máquina com 2 núcleos e incluem a abertura do programa.

## Como funciona

**Um autômato por enfermeiro.** O programa gera uma máquina com 818 estados. Cada estado guarda o dia, o último turno, os dias seguidos, as noites seguidas, o total trabalhado e se já houve um fim de semana livre. Uma regra vira uma transição que não existe. A restrição `AddAutomaton` obriga cada linha da escala a seguir um caminho válido.

**Somas para a cobertura.** A quantidade de pessoas por turno depende da equipe toda, então ela fica fora do autômato.

**Um objetivo para o equilíbrio.** A segunda versão minimiza a diferença entre quem faz mais noites e quem faz menos. Ela também ordena os enfermeiros por número de noites, para o solver não testar escalas que só trocam nomes.

## Como sei que está certo

`verificar.py` contém as regras escritas de outra forma, sem usar o autômato. Ele compara as duas versões em **todas as 4.782.969 sequências** de 14 dias. As duas aceitam as mesmas 8.420, sem nenhuma divergência.

## Como executar

Requisito: Python 3.12.

```bash
git clone https://github.com/arturgarcia13/nurse_schedule.git
cd nurse_schedule
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python escala_enfermeiros.py     # só as regras
python escala_equilibrada.py     # com noites equilibradas
```

Testes, com a verificação exaustiva (cerca de 1 minuto):

```bash
pip install pytest
python -m pytest tests
```

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `escala_enfermeiros.py` | Autômato, modelo e impressão da escala |
| `escala_equilibrada.py` | Extensão com o objetivo de equilíbrio |
| `verificar.py` | Verificador independente |
| `exemplo2.py` | Exemplo da disciplina, ponto de partida do trabalho |
| [`Como funciona a escala de enfermeiros.md`](Como%20funciona%20a%20escala%20de%20enfermeiros.md) | Explicação passo a passo |
| `progress.md`, `feature_list.json`, `receipts/` | Registro do trabalho |

## Limitações

- O modelo não considera preferências, férias nem qualificações diferentes.
- O equilíbrio trata só das noites. Fins de semana podem ficar desiguais.
- As regras são de um exercício e não representam a legislação trabalhista.

## Origem

O projeto começou como atividade da disciplina Programação por Restrições (CC0335), na Universidade Federal do Ceará (2026.2). A versão equilibrada é uma extensão posterior.
