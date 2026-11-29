"""
Etapa 4: Análise Estatística Exploratória e Geração de Visualizações.
Lê a base higienizada ('data/processed/metacritic_limpo.csv'), imprime métricas
descritivas, correlações de Pearson, distribuição de consenso/divergência e
exporta 4 figuras limpas em 300 DPI para 'reports/figures/'.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from config import FIGURES_DIR, LIMPO_CSV

LIMITE_DIVERGENCIA = 10  # Diferenças de até ±10 pontos são classificadas como consenso.
FAIXAS_DURACAO = [0, 89, 104, 119, 139, 1000]
ROTULOS_DURACAO = [
    "< 90 min",
    "90–104 min",
    "105–119 min",
    "120–139 min",
    "≥ 140 min",
]
COLUNAS_NUMERICAS = [
    "metascore",
    "user_score_100",
    "divergencia_critica_publico",
    "duracao_min",
    "qtd_criticas",
    "qtd_usuarios",
]
COLUNAS_CORRELACAO = [
    "metascore",
    "user_score_100",
    "duracao_min",
    "qtd_criticas",
    "qtd_usuarios",
]

# Paleta semântica unificada em todo o artigo
COR_CRITICA = "#264653"    # Azul-petróleo escuro
COR_PUBLICO = "#E76F51"    # Coral terracota
COR_CONSENSO = "#CBD5E1"   # Cinza neutro suave

# Configuração estética global
sns.set_theme(style="whitegrid", context="paper", font_scale=1.15)
plt.rcParams.update({
    "figure.dpi": 300,
    "axes.edgecolor": "#CCCCCC",
    "axes.linewidth": 0.8,
    "grid.color": "#EAEAEA",
    "grid.linestyle": "--",
    "grid.linewidth": 0.7,
    "axes.titleweight": "bold",
    "axes.titlesize": 12,
})


def expandir_generos(df: pd.DataFrame) -> pd.DataFrame:
    """Expande os gêneros separados por '|', mantendo uma linha por gênero."""
    df_gen = df.assign(
        genero=df["generos_busca"].str.split("|")
    ).explode("genero")
    df_gen["genero"] = df_gen["genero"].str.title()
    return df_gen


def resumir_por_genero(df_gen: pd.DataFrame) -> pd.DataFrame:
    """Calcula as medidas descritivas atuais por gênero."""
    return (
        df_gen.groupby("genero")
        .agg(
            qtd_filmes=("url", "count"),
            media_metascore=("metascore", "mean"),
            mediana_metascore=("metascore", "median"),
            media_user_100=("user_score_100", "mean"),
            mediana_user_100=("user_score_100", "median"),
            divergencia_media=("divergencia_critica_publico", "mean"),
            duracao_media_min=("duracao_min", "mean"),
        )
        .round(2)
        .sort_values(by="media_metascore", ascending=False)
    )


def classificar_divergencia(valor: float) -> str:
    """Classifica a diferença em consenso ou divergência além do limite de ±10 pontos."""
    if valor < -LIMITE_DIVERGENCIA:
        return "Público > Crítica (>10 pts)"
    if valor > LIMITE_DIVERGENCIA:
        return "Crítica > Público (>10 pts)"
    return "Consenso (±10 pts)"


def calcular_distribuicao_divergencia(
    df_gen: pd.DataFrame,
    resumo_genero: pd.DataFrame,
) -> pd.DataFrame:
    """Calcula os percentuais de consenso e divergência por gênero."""
    tabela = (
        pd.crosstab(
            df_gen["genero"],
            df_gen["faixa_div"],
            normalize="index",
        ) * 100
    ).round(1)
    colunas_ordem = [
        "Público > Crítica (>10 pts)",
        "Consenso (±10 pts)",
        "Crítica > Público (>10 pts)",
    ]
    return tabela.reindex(
        index=resumo_genero.index,
        columns=colunas_ordem,
        fill_value=0.0,
    )


def calcular_sazonalidade(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula volume e notas médias por trimestre."""
    return (
        df.groupby("trimestre_lancamento")
        .agg(
            qtd_filmes=("url", "count"),
            media_metascore=("metascore", "mean"),
            media_user_100=("user_score_100", "mean"),
        )
        .round(2)
    )


def imprimir_estatisticas(
    df: pd.DataFrame,
    resumo_genero: pd.DataFrame,
    tabela_div_pct: pd.DataFrame,
    resumo_trim: pd.DataFrame,
) -> None:
    """Imprime os resultados descritivos atuais no mesmo formato."""
    print("=== 1. ESTATÍSTICAS GERAIS DA BASE LIMPA ===")
    print(df[COLUNAS_NUMERICAS].describe().round(2).to_string())

    print("\n=== 2. MÉDIAS E MEDIANAS POR GÊNERO ===")
    print(resumo_genero.to_string())

    print("\n=== 2B. DISTRIBUIÇÃO PERCENTUAL DE CONSENSO E DIVERGÊNCIA POR GÊNERO ===")
    print(tabela_div_pct.to_string())

    print("\n=== 3. CORRELAÇÕES DE PEARSON (BASE ÚNICA) ===")
    corr = df[COLUNAS_CORRELACAO].corr().round(3)
    print(corr.to_string())

    print("\n=== 4. SAZONALIDADE POR TRIMESTRE DE LANÇAMENTO ===")
    print(resumo_trim.to_string())


def gerar_grafico_notas_por_genero(resumo_genero: pd.DataFrame) -> None:
    """Gera o gráfico de halteres das notas médias por gênero."""
    df_dumb = resumo_genero.iloc[::-1]
    y_pos = np.arange(len(df_dumb))
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.hlines(
        y=y_pos,
        xmin=df_dumb["media_user_100"],
        xmax=df_dumb["media_metascore"],
        color="#94A3B8",
        linewidth=2.8,
        zorder=1,
    )
    ax.scatter(
        df_dumb["media_metascore"], y_pos,
        color=COR_CRITICA, edgecolors="white", linewidths=1.3,
        s=95, label="Crítica (Metascore)", zorder=3
    )
    ax.scatter(
        df_dumb["media_user_100"], y_pos,
        color=COR_PUBLICO, edgecolors="white", linewidths=1.3,
        s=95, label="Público (User Score ×10)", zorder=4
    )
    for i, (_, row) in enumerate(df_dumb.iterrows()):
        vc = row["media_metascore"]
        vp = row["media_user_100"]
        if vc >= vp:
            ax.text(vc + 0.55, i, f"{vc:.1f}", va="center", ha="left",
                    fontsize=9.5, fontweight="bold", color=COR_CRITICA)
            ax.text(vp - 0.55, i, f"{vp:.1f}", va="center", ha="right",
                    fontsize=9.5, fontweight="bold", color=COR_PUBLICO)
        else:
            ax.text(vc - 0.55, i, f"{vc:.1f}", va="center", ha="right",
                    fontsize=9.5, fontweight="bold", color=COR_CRITICA)
            ax.text(vp + 0.55, i, f"{vp:.1f}", va="center", ha="left",
                    fontsize=9.5, fontweight="bold", color=COR_PUBLICO)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(df_dumb.index, fontsize=10.5)
    ax.set_xlim(51, 81)
    ax.set_xlabel("Pontuação Média Padronizada (0 a 100)")
    ax.set_title("Comparação das Notas Médias da Crítica e do Público por Gênero", pad=14)
    ax.xaxis.grid(True)
    ax.yaxis.grid(False)
    ax.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.95)
    sns.despine(top=True, right=True)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "notas_por_genero.png", bbox_inches="tight")
    plt.close()


def gerar_grafico_divergencia_por_genero(
    tabela_div_pct: pd.DataFrame,
) -> None:
    """Gera o gráfico empilhado de consenso e divergência por gênero."""
    df_pct_plot = tabela_div_pct.iloc[::-1]
    y_pos = np.arange(len(df_pct_plot))
    p_pub = df_pct_plot["Público > Crítica (>10 pts)"].values
    p_con = df_pct_plot["Consenso (±10 pts)"].values
    p_cri = df_pct_plot["Crítica > Público (>10 pts)"].values

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.barh(y_pos, p_pub, height=0.62, color=COR_PUBLICO,
            label="Público avalia melhor (> 10 pts)")
    ax.barh(y_pos, p_con, left=p_pub, height=0.62, color=COR_CONSENSO,
            label="Consenso (diferença ≤ 10 pts)")
    ax.barh(y_pos, p_cri, left=p_pub + p_con, height=0.62, color=COR_CRITICA,
            label="Crítica avalia melhor (> 10 pts)")

    for i in range(len(df_pct_plot)):
        if p_pub[i] >= 7:
            ax.text(p_pub[i] / 2, i, f"{p_pub[i]:.0f}%", va="center",
                    ha="center", fontsize=9, fontweight="bold", color="white")
        if p_con[i] >= 10:
            ax.text(p_pub[i] + p_con[i] / 2, i, f"{p_con[i]:.0f}%",
                    va="center", ha="center", fontsize=9, fontweight="bold",
                    color="#1E293B")
        if p_cri[i] >= 7:
            ax.text(p_pub[i] + p_con[i] + p_cri[i] / 2, i,
                    f"{p_cri[i]:.0f}%", va="center", ha="center",
                    fontsize=9, fontweight="bold", color="white")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(df_pct_plot.index, fontsize=10.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Proporção de Filmes no Gênero (%)")
    ax.set_title(
        "Proporção de Consenso e Divergência entre Crítica e Público por Gênero",
        pad=35,
    )
    ax.xaxis.grid(False)
    ax.yaxis.grid(False)
    ax.legend(
        loc="upper center", bbox_to_anchor=(0.5, 1.13),
        ncol=3, frameon=False, fontsize=9.5
    )
    sns.despine(top=True, right=True)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "divergencia_por_genero.png", bbox_inches="tight")
    plt.close()


def gerar_grafico_notas_por_duracao(df: pd.DataFrame) -> None:
    """Gera o gráfico de notas médias por faixa de duração."""
    # As faixas de duração são preservadas como [<90, 90–104, 105–119, 120–139, ≥140].
    df["faixa_duracao"] = pd.cut(
        df["duracao_min"],
        bins=FAIXAS_DURACAO,
        labels=ROTULOS_DURACAO,
    )
    resumo_dur = (
        df.groupby("faixa_duracao", observed=False)
        .agg(
            n=("url", "count"),
            critica=("metascore", "mean"),
            publico=("user_score_100", "mean"),
        )
        .reset_index()
    )

    x_dur = np.arange(len(resumo_dur))
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(
        x_dur, resumo_dur["critica"],
        marker="o", markersize=8.5, linewidth=2.5,
        color=COR_CRITICA, markeredgecolor="white", markeredgewidth=1.2,
        label="Crítica (Metascore)", zorder=3
    )
    ax.plot(
        x_dur, resumo_dur["publico"],
        marker="s", markersize=8, linewidth=2.5, linestyle="--",
        color=COR_PUBLICO, markeredgecolor="white", markeredgewidth=1.2,
        label="Público (User Score ×10)", zorder=3
    )

    for i, row in resumo_dur.iterrows():
        vc = row["critica"]
        vp = row["publico"]
        if vc >= vp:
            ax.text(i, vc + 0.65, f"{vc:.1f}", ha="center", va="bottom",
                    fontsize=9, fontweight="bold", color=COR_CRITICA)
            ax.text(i, vp - 0.75, f"{vp:.1f}", ha="center", va="top",
                    fontsize=9, fontweight="bold", color=COR_PUBLICO)
        else:
            ax.text(i, vp + 0.65, f"{vp:.1f}", ha="center", va="bottom",
                    fontsize=9, fontweight="bold", color=COR_PUBLICO)
            ax.text(i, vc - 0.75, f"{vc:.1f}", ha="center", va="top",
                    fontsize=9, fontweight="bold", color=COR_CRITICA)

    xticks_dur = [
        f"{row['faixa_duracao']}\n(n = {int(row['n'])})"
        for _, row in resumo_dur.iterrows()
    ]
    y_min = min(resumo_dur["critica"].min(), resumo_dur["publico"].min()) - 4.0
    y_max = max(resumo_dur["critica"].max(), resumo_dur["publico"].max()) + 4.0
    ax.set_xticks(x_dur)
    ax.set_xticklabels(xticks_dur)
    ax.set_xlim(-0.35, len(resumo_dur) - 0.65)
    ax.set_ylim(y_min, y_max)
    ax.set_xlabel("Faixa de Duração do Filme")
    ax.set_ylabel("Pontuação Média Padronizada (0 a 100)")
    ax.set_title("Nota Média da Crítica e do Público por Faixa de Duração", pad=14)
    ax.xaxis.grid(False)
    ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.95)
    sns.despine(top=True, right=True)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "notas_por_duracao.png", bbox_inches="tight")
    plt.close()


def gerar_grafico_sazonalidade(resumo_trim: pd.DataFrame) -> None:
    """Gera o painel duplo de volume e notas por trimestre."""
    trimestres = [
        "1º Tri\n(Jan–Mar)",
        "2º Tri\n(Abr–Jun)",
        "3º Tri\n(Jul–Set)",
        "4º Tri\n(Out–Dez)",
    ]
    x_tri = np.arange(len(trimestres))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))

    qtds = resumo_trim["qtd_filmes"].values
    cores_vol = ["#94A3B8", "#64748B", "#475569", COR_CRITICA]
    bars_vol = ax1.bar(x_tri, qtds, width=0.52, color=cores_vol)
    for b in bars_vol:
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + 3, f"{int(h)}",
                 ha="center", va="bottom", fontsize=9.5,
                 fontweight="bold", color="#1E293B")
    ax1.set_xticks(x_tri)
    ax1.set_xticklabels(trimestres)
    ax1.set_ylim(0, 205)
    ax1.set_ylabel("Quantidade de Filmes")
    ax1.set_title("(a) Volume de Lançamentos por Trimestre", pad=12)
    ax1.xaxis.grid(False)
    sns.despine(ax=ax1, top=True, right=True)

    largura = 0.36
    b_crit = ax2.bar(
        x_tri - largura / 2,
        resumo_trim["media_metascore"],
        width=largura,
        color=COR_CRITICA,
        label="Crítica (Metascore)",
    )
    b_pub = ax2.bar(
        x_tri + largura / 2,
        resumo_trim["media_user_100"],
        width=largura,
        color=COR_PUBLICO,
        label="Público (User Score ×10)",
    )
    for b in b_crit:
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width() / 2, h + 1.2, f"{h:.1f}",
                 ha="center", va="bottom", fontsize=8.8,
                 fontweight="bold", color=COR_CRITICA)
    for b in b_pub:
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width() / 2, h + 1.2, f"{h:.1f}",
                 ha="center", va="bottom", fontsize=8.8,
                 fontweight="bold", color=COR_PUBLICO)
    ax2.set_xticks(x_tri)
    ax2.set_xticklabels(trimestres)
    ax2.set_ylim(0, 82)
    ax2.set_ylabel("Nota Média (0 a 100)")
    ax2.set_title("(b) Nota Média por Trimestre de Lançamento", pad=12)
    ax2.xaxis.grid(False)
    ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.95)
    sns.despine(ax=ax2, top=True, right=True)
    plt.tight_layout(w_pad=3.0)
    plt.savefig(FIGURES_DIR / "sazonalidade_trimestral.png", bbox_inches="tight")
    plt.close()


def main() -> None:
    """Carrega a base limpa, imprime as estatísticas e gera as quatro figuras."""
    df = pd.read_csv(LIMPO_CSV)
    df_gen = expandir_generos(df)
    resumo_genero = resumir_por_genero(df_gen)

    df_gen["faixa_div"] = (
        df_gen["divergencia_critica_publico"].apply(classificar_divergencia)
    )
    tabela_div_pct = calcular_distribuicao_divergencia(df_gen, resumo_genero)
    resumo_trim = calcular_sazonalidade(df)
    imprimir_estatisticas(df, resumo_genero, tabela_div_pct, resumo_trim)

    gerar_grafico_notas_por_genero(resumo_genero)
    gerar_grafico_divergencia_por_genero(tabela_div_pct)
    gerar_grafico_notas_por_duracao(df)
    gerar_grafico_sazonalidade(resumo_trim)

    print(f"\nGráficos atualizados salvos com sucesso em: {FIGURES_DIR}")


if __name__ == "__main__":
    main()