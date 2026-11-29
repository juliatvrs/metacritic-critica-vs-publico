"""
Etapa 3: Higienização, padronização e engenharia de atributos.
Lê os dados brutos em 'data/raw/metacritic_bruto.csv', remove registros incompletos,
normaliza escalas (0 a 100), calcula a divergência entre crítica e público e salva
a base final em 'data/processed/metacritic_limpo.csv'.
"""

import re
import pandas as pd
from config import BRUTO_CSV, LIMPO_CSV


COLUNAS_INTEIRAS = [
    "metascore",
    "duracao_min",
    "ano_lancamento",
    "mes_lancamento",
    "trimestre_lancamento",
]


def converter_duracao_minutos(texto: object) -> int | None:
    """Converte strings como '1 h 45 m', '2 h' ou '95 min' para minutos inteiros."""
    if pd.isna(texto) or not str(texto).strip():
        return None
    texto = str(texto).lower().strip()

    horas = re.search(r"(\d+)\s*h", texto)
    minutos = re.search(r"(\d+)\s*m(?:in)?\b", texto)

    total = 0
    if horas:
        total += int(horas.group(1)) * 60
    if minutos:
        total += int(minutos.group(1))

    return total if total > 0 else None


def limpar_registros(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Limpa o bruto e mantém o esquema utilizado pelas análises finais."""
    total_inicial = len(df)

    # O Metacritic usa "sci---fi" na URL; o valor final é normalizado para "sci-fi".
    df = df.drop_duplicates(subset=["url"]).copy()
    df["generos_busca"] = df["generos_busca"].str.replace("sci---fi", "sci-fi", regex=False)

    df["metascore"] = pd.to_numeric(df["metascore"], errors="coerce")
    df["user_score"] = pd.to_numeric(df["user_score"], errors="coerce")
    df["qtd_criticas"] = pd.to_numeric(df["qtd_criticas"], errors="coerce")
    df["qtd_usuarios"] = pd.to_numeric(df["qtd_usuarios"], errors="coerce")
    df["duracao_min"] = df["duracao_bruta"].apply(converter_duracao_minutos)

    # User Score usa escala 0–10; a multiplicação por 10 alinha-o ao Metascore 0–100.
    df["user_score_100"] = df["user_score"] * 10
    df["divergencia_critica_publico"] = df["metascore"] - df["user_score_100"]

    df["data_dt"] = pd.to_datetime(df["data_lancamento"], errors="coerce")
    df["ano_lancamento"] = df["data_dt"].dt.year
    df["mes_lancamento"] = df["data_dt"].dt.month
    df["trimestre_lancamento"] = df["data_dt"].dt.quarter

    df_limpo = df.dropna(
        subset=["metascore", "user_score_100", "duracao_min", "ano_lancamento"]
    ).copy()

    for col in COLUNAS_INTEIRAS:
        df_limpo[col] = df_limpo[col].astype(int)

    df_limpo = df_limpo.drop(columns=["data_dt"])
    return df, df_limpo, total_inicial


def imprimir_auditoria(
    df: pd.DataFrame,
    df_limpo: pd.DataFrame,
    total_inicial: int,
) -> None:
    """Exibe o relatório de auditoria da limpeza."""
    # Relatório de auditoria para documentar na Metodologia do artigo SBC
    print("=== RELATÓRIO DE LIMPEZA DE DADOS ===")
    print(f"Registros brutos lidos:          {total_inicial}")
    print(f"Sem Metascore (tbd/vazio):       {df['metascore'].isna().sum()}")
    print(f"Sem User Score (tbd/vazio):      {df['user_score_100'].isna().sum()}")
    print(f"Sem duração válida:              {df['duracao_min'].isna().sum()}")
    print(f"Registros válidos no CSV final:  {len(df_limpo)}")
    taxa_aproveitamento = len(df_limpo) / total_inicial if total_inicial else 0.0
    print(f"Taxa de aproveitamento da base:  {taxa_aproveitamento:.1%}")


def main() -> None:
    """Executa a limpeza do CSV bruto e grava a base processada."""
    df = pd.read_csv(BRUTO_CSV)
    df, df_limpo, total_inicial = limpar_registros(df)
    df_limpo.to_csv(LIMPO_CSV, index=False, encoding="utf-8")
    imprimir_auditoria(df, df_limpo, total_inicial)


if __name__ == "__main__":
    main()