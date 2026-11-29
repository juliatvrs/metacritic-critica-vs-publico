"""
Etapa 2: Extração de metadados detalhados dos filmes no Metacritic.
Lê as URLs únicas em 'data/raw/urls_filmes.csv', coleta dados estruturados
(JSON-LD + regex no HTML) com suporte a retomada e salva em 'data/raw/metacritic_bruto.csv'.
"""

import csv
import json
import re
import time
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup
from config import BRUTO_CSV, URLS_CSV

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

COLUNAS = [
    "url",
    "titulo",
    "data_lancamento",
    "generos_site",
    "generos_busca",
    "classificacao",
    "diretor",
    "duracao_bruta",
    "metascore",
    "qtd_criticas",
    "user_score",
    "qtd_usuarios",
]


def carregar_urls_unicas(caminho: Path) -> list[tuple[str, str]]:
    """Agrupa os gêneros de busca por URL para evitar requisições repetidas."""
    mapa: dict[str, set[str]] = {}
    with open(caminho, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            url = row["url"]
            mapa.setdefault(url, set()).add(row["genero_busca"])
    return [(url, "|".join(sorted(gens))) for url, gens in mapa.items()]


def carregar_ja_coletadas(caminho: Path) -> set[str]:
    """Lê URLs já salvas no CSV bruto para permitir retomada segura."""
    if not caminho.exists():
        return set()
    with open(caminho, "r", encoding="utf-8") as f:
        return {row["url"] for row in csv.DictReader(f) if row.get("url")}


def extrair_diretor(dados_json: dict[str, Any]) -> str:
    """Extrai e concatena os nomes dos diretores presentes no JSON-LD."""
    diretor = dados_json.get("director")
    if isinstance(diretor, list):
        return "|".join(d.get("name", "") for d in diretor if isinstance(d, dict))
    if isinstance(diretor, dict):
        return diretor.get("name", "")
    return ""


def carregar_json_ld(soup: BeautifulSoup) -> dict[str, Any]:
    """Carrega o primeiro bloco JSON-LD válido a partir de um objeto BeautifulSoup."""
    script_json = soup.find("script", type="application/ld+json")
    if not script_json or not script_json.string:
        return {}

    try:
        dados = json.loads(script_json.string)
    except json.JSONDecodeError as erro:
        print(f"[AVISO] JSON-LD inválido: {erro}")
        return {}

    return dados if isinstance(dados, dict) else {}


def extrair_dados_filme(
    html: str,
    url: str,
    generos_busca: str,
) -> dict[str, object]:
    """Extrai metadados JSON-LD e os campos textuais específicos da página."""
    soup = BeautifulSoup(html, "html.parser")
    dados_json = carregar_json_ld(soup)

    rating = dados_json.get("aggregateRating") or {}
    generos_site = dados_json.get("genre") or []
    if isinstance(generos_site, str):
        generos_site = [generos_site]

    texto_pagina = soup.get_text(" | ", strip=True)

    # Duração extraída do HTML para evitar o bug PT3M27S do JSON-LD
    match_duracao = re.search(
        r"\b(\d+\s*h(?:\s*\d+\s*m)?|\d+\s*m(?:in)?)\b", texto_pagina, re.IGNORECASE
    )
    duracao_bruta = match_duracao.group(1) if match_duracao else ""

    # User Score e contagem de avaliações de usuários
    user_score = ""
    qtd_usuarios = ""
    match_user = re.search(
        r"User score.*?Based on\s+([\d,]+)\s+User Ratings\s*\|\s*(\d+(?:\.\d+)?|tbd)",
        texto_pagina,
        re.IGNORECASE,
    )
    if match_user:
        qtd_usuarios = match_user.group(1).replace(",", "")
        user_score = match_user.group(2)
    else:
        tag_user = soup.select_one('[data-testid="user-score-info"] .c-siteReviewScore span')
        if tag_user:
            user_score = tag_user.get_text(strip=True)

    return {
        "url": url,
        "titulo": dados_json.get("name", ""),
        "data_lancamento": dados_json.get("datePublished", ""),
        "generos_site": "|".join(generos_site),
        "generos_busca": generos_busca,
        "classificacao": dados_json.get("contentRating", ""),
        "diretor": extrair_diretor(dados_json),
        "duracao_bruta": duracao_bruta,
        "metascore": rating.get("ratingValue", ""),
        "qtd_criticas": rating.get("reviewCount", ""),
        "user_score": user_score,
        "qtd_usuarios": qtd_usuarios,
    }


def main() -> None:
    """Coleta os metadados pendentes e mantém o CSV bruto atualizado."""
    fila = carregar_urls_unicas(URLS_CSV)
    concluidas = carregar_ja_coletadas(BRUTO_CSV)
    pendentes = [(u, g) for u, g in fila if u not in concluidas]

    print(f"Total único: {len(fila)} | Já coletados: {len(concluidas)} | Pendentes: {len(pendentes)}")

    arquivo_novo = not BRUTO_CSV.exists()
    session = requests.Session()
    session.headers.update(HEADERS)

    with open(BRUTO_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUNAS)
        if arquivo_novo:
            writer.writeheader()

        for idx, (url, generos_busca) in enumerate(pendentes, start=1):
            try:
                resp = session.get(url, timeout=15)
                if resp.status_code != 200:
                    print(f"[{idx}/{len(pendentes)}] Status {resp.status_code} em {url}")
                    time.sleep(2)
                    continue

                registro = extrair_dados_filme(resp.text, url, generos_busca)
                writer.writerow(registro)
                f.flush()

                print(
                    f"[{idx}/{len(pendentes)}] {registro['titulo']} | "
                    f"Meta: {registro['metascore']} | User: {registro['user_score']} | "
                    f"Dur: {registro['duracao_bruta']}"
                )
                time.sleep(1.5)

            except requests.RequestException as e:
                print(f"[{idx}/{len(pendentes)}] Falha de conexão em {url}: {e}")
                time.sleep(3)
            except (csv.Error, OSError, KeyError, TypeError, ValueError, AttributeError) as e:
                print(f"[{idx}/{len(pendentes)}] Erro em {url}: {e}")
                time.sleep(3)


if __name__ == "__main__":
    main()