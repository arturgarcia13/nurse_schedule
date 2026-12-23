"""Desenha as duas escalas lado a lado. Uso: python docs/gerar_figura.py (exige matplotlib)."""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from escala_enfermeiros import DIAS_SEMANA, DIURNO, NOTURNO, gerar_escala
from escala_equilibrada import diferenca_de_noites, gerar_escala_equilibrada

CORES = {0: ("#f1f1f1", "#8a8a8a", "F"), DIURNO: ("#f2a600", "#191919", "D"), NOTURNO: ("#257de0", "white", "N")}


def desenhar(eixo, escala, titulo):
    ordenada = sorted(escala, key=lambda linha: -linha.count(NOTURNO))
    for e, linha in enumerate(ordenada):
        for d, turno in enumerate(linha):
            fundo, texto, sigla = CORES[turno]
            eixo.add_patch(plt.Rectangle((d + 0.04, e + 0.06), 0.92, 0.88, color=fundo, lw=0))
            eixo.text(d + 0.5, e + 0.5, sigla, ha="center", va="center", color=texto, fontsize=9)
        eixo.text(14.3, e + 0.5, str(linha.count(NOTURNO)), va="center", fontsize=11, color="#191919")
    eixo.text(14.3, -0.45, "noites", fontsize=9, color="#666666", ha="center")
    eixo.set_xlim(0, 15)
    eixo.set_ylim(8, -0.9)
    eixo.set_xticks([d + 0.5 for d in range(14)], [DIAS_SEMANA[d % 7][0] for d in range(14)])
    eixo.set_yticks([])
    eixo.tick_params(length=0, colors="#666666")
    for lado in eixo.spines.values():
        lado.set_visible(False)
    eixo.set_title(titulo, loc="left", fontsize=12, color="#191919")


figura, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.2), dpi=150)
primeira, (segunda, _) = gerar_escala(), gerar_escala_equilibrada()
desenhar(a, primeira, f"Só as regras: diferença de {diferenca_de_noites(primeira)} noites")
desenhar(b, segunda, f"Equilibrada: diferença de {diferenca_de_noites(segunda)} noite")
figura.text(0.5, 0.025, "N noturno    D diurno    F folga    Cada linha é um enfermeiro", ha="center", color="#666666", fontsize=10)
figura.tight_layout(rect=(0, 0.07, 1, 1))
figura.savefig(RAIZ / "docs" / "escalas.png", facecolor="white")
