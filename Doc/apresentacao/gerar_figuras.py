"""Gera as figuras da apresentação a partir dos artefatos locais (Parquet/JSON).

Não acessa portal, API ANA nem banco. Lê `resultados_v2/`, a execução de
recalibração `pfthm_recal_20261119T221745Z` e `Doc/pipeline/avaliacao_modelos_ipt.json`.
Saída: PNGs em `Doc/apresentacao/figuras/`.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "resultados_v2"
RECAL = ROOT / "resultados_recalibracao" / "pfthm_recal_20261119T221745Z"
OUT = Path(__file__).resolve().parent / "figuras"

NAVY, TEAL, ORANGE, GOLD, GRAY, LIGHT = "#1F3A5F", "#2A9D8F", "#E76F51", "#E9C46A", "#6C757D", "#DCE3EA"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.titlesize": 12.5, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25,
    "figure.dpi": 200, "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.facecolor": "white",
})


def fmt_int(value):
    return f"{int(value):,}".replace(",", ".")


def fig_cobertura(wide):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.4), gridspec_kw={"width_ratios": [1.1, 1]})
    per_year = wide.groupby("ano").size()
    ax1.bar(per_year.index, per_year.values, color=NAVY, width=.75)
    for x, y in per_year.items():
        ax1.text(x, y + 40, fmt_int(y), ha="center", va="bottom", fontsize=7.5, color=GRAY)
    ax1.set_title("Coletas por ano (39.750 coletas, 2010–2026)")
    ax1.set_xticks(per_year.index)
    ax1.set_xticklabels(per_year.index, rotation=45, fontsize=9)
    ax1.set_ylabel("coletas (ponto, data, hora)")
    ax1.set_ylim(0, per_year.max() * 1.15)
    stations = wide.drop_duplicates("codigo_ponto")
    per_ugrhi = stations.groupby("ugrhi").size().sort_values()
    labels = [u.replace(" - ", "  ").title().replace("Ti", "Ti").replace("/", " / ") for u in per_ugrhi.index]
    ax2.barh(labels, per_ugrhi.values, color=TEAL)
    for i, v in enumerate(per_ugrhi.values):
        ax2.text(v + 1.5, i, str(v), va="center", fontsize=8, color=GRAY)
    ax2.set_title("Pontos de monitoramento por UGRHI (659 pontos, 22 UGRHIs)")
    ax2.tick_params(axis="y", labelsize=7.8)
    ax2.set_xlim(0, per_ugrhi.max() * 1.15)
    ax2.set_xlabel("pontos")
    fig.tight_layout()
    fig.savefig(OUT / "fig_cobertura.png")
    plt.close(fig)


def fig_censura(wide):
    total = wide.qtd_parametros_medidos.sum()
    censored = wide.qtd_parametros_censurados.sum()
    exact = total - censored
    fig, ax = plt.subplots(figsize=(4.6, 4.6))
    ax.grid(False)
    wedges, _ = ax.pie([exact, censored], colors=[NAVY, ORANGE], startangle=90, counterclock=False,
                       wedgeprops={"width": .38, "edgecolor": "white", "linewidth": 2})
    ax.text(0, .12, f"{fmt_int(total)}", ha="center", va="center", fontsize=15, fontweight="bold", color=NAVY)
    ax.text(0, -.14, "medições", ha="center", va="center", fontsize=10.5, color=GRAY)
    ax.legend(wedges, [f"Exatas (=): {exact / total * 100:.1f}%", f"Censuradas (<, ≤): {censored / total * 100:.1f}%"],
              loc="upper center", bbox_to_anchor=(.5, .02), frameon=False, fontsize=10, ncol=1)
    ax.set_title("Qualificadores nas medições brutas", pad=4)
    fig.savefig(OUT / "fig_censura.png")
    plt.close(fig)


def fig_nitrogenio(wide):
    counts = wide.origem_nitrogenio_total.value_counts().reindex(["Medido", "Soma completa", "Indeterminado"])
    fig, ax = plt.subplots(figsize=(6.2, 3.1))
    colors = [TEAL, GOLD, LIGHT]
    bars = ax.barh(counts.index[::-1], counts.values[::-1], color=colors[::-1], edgecolor="none")
    total = counts.sum()
    for bar, value in zip(bars, counts.values[::-1]):
        ax.text(value + 300, bar.get_y() + bar.get_height() / 2, f"{fmt_int(value)}  ({value / total * 100:.1f}%)",
                va="center", fontsize=9.5, color=NAVY)
    ax.set_xlim(0, counts.max() * 1.42)
    ax.set_title("Origem do nitrogênio total por coleta (n = 39.750)")
    ax.set_xlabel("coletas")
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_nitrogenio.png")
    plt.close(fig)


def fig_scatter_ipt(base, recal_coef):
    pairs = base.loc[base.pfthm_observado_ug_l.notna() & base.cod_observado_mg_l.notna()]
    x_max = 20
    shown = pairs.loc[pairs.cod_observado_mg_l.le(x_max)]
    fig, ax = plt.subplots(figsize=(8.2, 5))
    ax.scatter(shown.cod_observado_mg_l, shown.pfthm_observado_ug_l, s=9, alpha=.28, color=NAVY,
               edgecolors="none", label=f"Pares exatos COD–PFTHM (n = {fmt_int(len(pairs))}, 113 pontos)")
    x = np.linspace(1, x_max, 400)
    ax.plot(x, 235 + 15.9 * x, color=GOLD, lw=2.2, label="IPT eq. 1 (ANOR02300), JFM = 0")
    ax.plot(x, 235 + 15.9 * x + 282, color=GOLD, lw=1.6, ls="--", label="IPT eq. 1, JFM = 1 (jan–mar)")
    ax.plot(x, -1983 + 669 * x - 43.3 * x ** 2, color=ORANGE, lw=2.2, label="IPT eq. 2 (ARPE02800): −1983 + 669·COD − 43,3·COD²")
    a, b, c = recal_coef["intercepto"], recal_coef["cod"], recal_coef["cod_quadrado"]
    ax.plot(x, a + b * x + c * x ** 2, color=TEAL, lw=2.8, label="Quadrático recalibrado: 152,95 + 45,81·COD − 0,2807·COD²")
    ax.axhspan(-600, 0, color=ORANGE, alpha=.08, lw=0)
    ax.text(x_max - .3, -300, "região de previsões negativas\n(rejeitadas, preservadas em *_bruto)", ha="right", va="center",
            fontsize=8.5, color=ORANGE)
    ax.set_xlim(0, x_max)
    ax.set_ylim(-600, 1700)
    ax.set_xlabel("COD — carbono orgânico dissolvido (mg/L)")
    ax.set_ylabel("PFTHM (µg/L)")
    ax.set_title("Equações históricas do IPT (2012) e modelo recalibrado sobre os pares observados")
    ax.legend(fontsize=8.3, loc="upper left", frameon=True, framealpha=.95)
    outside = int(pairs.cod_observado_mg_l.gt(x_max).sum())
    ax.text(.99, .02, f"{outside} pares com COD > {x_max} mg/L fora da janela (máx. 166 mg/L)",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color=GRAY)
    fig.tight_layout()
    fig.savefig(OUT / "fig_scatter_ipt.png")
    plt.close(fig)


def fig_validacao(report):
    validation = report["validacao"]
    names = {
        "modelo2": "Quadrático", "misto_lambda_10": "Misto λ = 10", "misto_lambda_1": "Misto λ = 1",
        "misto_lambda_100": "Misto λ = 100", "misto_lambda_1000": "Misto λ = 1.000", "modelo1": "Linear + JFM",
    }
    rows = [(names[k], validation[k]["criterio_selecao_rmse"], validation[k]["validacao_temporal"]["rmse_ug_l"],
             validation[k]["validacao_espacial"]["rmse_ug_l"]) for k in names]
    ref = validation["media_treino_referencia"]
    rows.append(("Média do treino (referência)", np.mean([ref["validacao_temporal"]["rmse_ug_l"], ref["validacao_espacial"]["rmse_ug_l"]]),
                 ref["validacao_temporal"]["rmse_ug_l"], ref["validacao_espacial"]["rmse_ug_l"]))
    rows.sort(key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(8.4, 4.1))
    y = np.arange(len(rows))[::-1]
    colors = [TEAL if r[0] == "Quadrático" else (GRAY if "referência" in r[0] else NAVY) for r in rows]
    ax.barh(y, [r[1] for r in rows], color=colors, height=.58)
    ax.scatter([r[2] for r in rows], y + .12, marker="|", s=140, color=GOLD, lw=2.2, label="RMSE validação temporal (2021–2022)", zorder=3)
    ax.scatter([r[3] for r in rows], y - .12, marker="|", s=140, color=ORANGE, lw=2.2, label="RMSE validação espacial (grupo 1)", zorder=3)
    for yi, r in zip(y, rows):
        ax.text(r[1] + 1.2, yi, f"{r[1]:.2f}", va="center", fontsize=9.5, color=NAVY, fontweight="bold" if r[0] == "Quadrático" else "normal")
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=10)
    ax.set_xlim(140, 215)
    ax.set_xlabel("critério de seleção: média dos RMSE brutos das duas validações (µg/L) — menor é melhor")
    ax.set_title("Seleção de estrutura nas validações (ajuste inicial: treino ≤ 2020, 2.214 coletas)")
    ax.legend(fontsize=8.5, loc="upper right", frameon=True)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_validacao.png")
    plt.close(fig)


def fig_testes(report):
    tests = report["testes_reservados"]
    models = [("media_ajuste_referencia", "Média do ajuste"), ("ipt_historico_1", "IPT eq. 1"),
              ("modelo1", "Linear recal."), ("misto_lambda_10", "Misto λ=10"), ("modelo2", "Quadrático recal.")]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.3))
    width = .38
    for ax, metric, label, limit in [(axes[0], "rmse_ug_l", "RMSE (µg/L)", 320), (axes[1], "r2", "R²", .42)]:
        x = np.arange(len(models))
        temporal = [tests["teste_temporal"][k][metric] for k, _ in models]
        spatial = [tests["teste_espacial"][k][metric] for k, _ in models]
        b1 = ax.bar(x - width / 2, temporal, width, color=NAVY, label="Teste temporal (2023–2026, n = 1.105)")
        b2 = ax.bar(x + width / 2, spatial, width, color=TEAL, label="Teste espacial (24 pontos reservados, n = 1.170)")
        for bars in (b1, b2):
            for bar in bars:
                h = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2, h + (3 if metric == "rmse_ug_l" else .008) * (1 if h >= 0 else -4),
                        f"{h:.2f}" if metric == "rmse_ug_l" else f"{h:.3f}", ha="center", va="bottom", fontsize=8)
        ax.set_xticks(x)
        ax.set_xticklabels([m for _, m in models], fontsize=9.5)
        ax.set_ylabel(label)
        ax.set_title(f"{label} nos testes reservados (métricas brutas)")
        ax.grid(axis="x", visible=False)
        if metric == "r2":
            ax.axhline(0, color=GRAY, lw=.8)
            ax.set_ylim(-.06, limit)
        else:
            ax.set_ylim(0, limit)
    axes[0].legend(fontsize=8.5, loc="upper left", frameon=True, framealpha=.95)
    axes[0].set_xlabel("IPT eq. 2 fora de escala: RMSE 675 (temporal) e 31.768 µg/L (espacial)", color=ORANGE, fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "fig_testes.png")
    plt.close(fig)


def fig_pfthm_dist(base, recal):
    obs = base.loc[base.pfthm_observado_ug_l.notna()]
    p = obs.pfthm_observado_ug_l
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.4), gridspec_kw={"width_ratios": [1, 1.15], "wspace": .28})
    clip_at = 1500
    ax1.hist(p.clip(upper=clip_at), bins=np.arange(0, clip_at + 50, 50), color=NAVY, alpha=.9, edgecolor="white", lw=.4)
    top = ax1.get_ylim()[1]
    for value, label, color, ha, dx, frac in [
        (p.median(), f"mediana\n{p.median():.0f} µg/L", TEAL, "right", -12, .97),
        (400, "400 µg/L\n(proxy IPT)", ORANGE, "left", 12, .80),
        (461.334, "461 µg/L → THM 100\n(reta histórica)", GOLD, "left", 12, .97),
    ]:
        ax1.axvline(value, color=color, lw=2, ls="--")
        ax1.text(value + dx, top * frac, label, color=color, fontsize=8.5, va="top", ha=ha,
                 bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "none", "alpha": .85})
    ax1.set_title(f"PFTHM observado exato (n = {fmt_int(len(p))}, 120 pontos)")
    ax1.set_xlabel(f"PFTHM (µg/L); > {fmt_int(clip_at)} agrupados na última barra (máx. {fmt_int(p.max())})")
    ax1.set_ylabel("medições")
    ax1.text(.99, .55, f"> 100: {(p > 100).mean() * 100:.1f}%\n> 373: {(p > 373.334).mean() * 100:.1f}%\n"
                       f"> 400: {(p > 400).mean() * 100:.1f}%\n> 461: {(p > 461.334).mean() * 100:.1f}%",
             transform=ax1.transAxes, ha="right", va="top", fontsize=9.5, color=NAVY,
             bbox={"boxstyle": "round", "fc": "white", "ec": LIGHT})
    yearly = obs.groupby("ano").pfthm_observado_ug_l.agg(["median", "count"])
    ax2b = ax2.twinx()
    ax2b.bar(yearly.index, yearly["count"], color=LIGHT, width=.7, zorder=1)
    ax2b.set_ylabel("medições no ano", color=GRAY)
    ax2b.tick_params(axis="y", colors=GRAY)
    ax2b.grid(False)
    ax2.set_zorder(ax2b.get_zorder() + 1)
    ax2.patch.set_visible(False)
    ax2.plot(yearly.index, yearly["median"], color=ORANGE, lw=2.4, marker="o", ms=5, zorder=3, label="mediana anual do PFTHM observado")
    recal_u = recal.loc[recal.pfthm_recalibrado_ug_l.notna()]
    recal_year = recal_u.assign(ano=pd.to_datetime(recal_u.data_coleta).dt.year).groupby("ano").pfthm_recalibrado_ug_l.median()
    ax2.plot(recal_year.index, recal_year.values, color=TEAL, lw=1.8, ls="--", marker="s", ms=3.5, zorder=3,
             label="mediana anual das previsões recalibradas utilizáveis")
    ax2.axhline(400, color=GRAY, lw=1, ls=":")
    ax2.text(2010, 408, "400 µg/L", fontsize=8, color=GRAY)
    ax2.set_ylim(0, 480)
    ax2.set_xticks(yearly.index)
    ax2.set_xticklabels(yearly.index, rotation=45, fontsize=9)
    ax2.set_ylabel("PFTHM (µg/L)")
    ax2.set_title("Mediana anual: PFTHM observado × previsões recalibradas")
    ax2.legend(fontsize=8.5, loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(OUT / "fig_pfthm_dist.png")
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wide = pd.read_parquet(RESULTS / "features_coletas_wide.parquet",
                           columns=["codigo_ponto", "ano", "ugrhi", "qtd_parametros_medidos",
                                    "qtd_parametros_censurados", "origem_nitrogenio_total"])
    base = pd.read_parquet(RESULTS / "estudo_thm_base.parquet",
                           columns=["codigo_ponto", "data_coleta", "ano", "cod_observado_mg_l", "pfthm_observado_ug_l"])
    recal = pd.read_parquet(RECAL / "predicoes_pfthm_recalibradas.parquet",
                            columns=["codigo_ponto", "data_coleta", "pfthm_recalibrado_ug_l"])
    report = json.loads((RECAL / "modelos_e_avaliacao.json").read_text(encoding="utf-8"))
    coef = report["coeficientes_finais_ajustados_sem_testes"]["modelo2"]["coeficientes_unidades_originais"]
    fig_cobertura(wide)
    fig_censura(wide)
    fig_nitrogenio(wide)
    fig_scatter_ipt(base, coef)
    fig_validacao(report)
    fig_testes(report)
    fig_pfthm_dist(base, recal)
    print("Figuras geradas em", OUT)
    for path in sorted(OUT.glob("*.png")):
        print(" ", path.name)


if __name__ == "__main__":
    main()
