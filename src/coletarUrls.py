"""
Etapa 1: Coleta de URLs de filmes por gênero no Metacritic.
Percorre as páginas de listagem das categorias selecionadas e salva
os links únicos em 'data/raw/urls_filmes.csv'.
"""

import csv
import time
import requests
from bs4 import BeautifulSoup
from requests import Session
from config import URLS_CSV

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

GENEROS = ["action", "comedy", "documentary", "drama", "horror", "sci---fi"]
PAGINAS_POR_GENERO = 4
URL_TEMPLATE = (
    "https://www.metacritic.com/browse/movie/all/{genero}/all-time/new/"
    "?pageSize=100&page={pagina}"
)


def criar_sessao() -> Session:
    """Cria a sessão HTTP configurada com os cabeçalhos do projeto."""
    session = requests.Session()
    session.headers.update(HEADERS)
    return session


def extrair_links(soup: BeautifulSoup) -> list[str]:
    """Extrai os links de filmes da página, preservando os dois seletores atuais."""
    cards = soup.select("a.c-finderProductCard_container[href^='/movie/']")
    if cards:
        return [card["href"] for card in cards]

    return [
        link["href"]
        for link in soup.find_all("a", href=True)
        if link["href"].startswith("/movie/")
        and link["href"].count("/") == 3
    ]


def coletar_genero(
    session: Session,
    genero: str,
) -> list[dict[str, object]]:
    """Coleta as páginas configuradas de um gênero e retorna registros únicos."""
    registros: list[dict[str, object]] = []

    for pagina in range(1, PAGINAS_POR_GENERO + 1):
        url = URL_TEMPLATE.format(genero=genero, pagina=pagina)
        try:
            resp = session.get(url, timeout=15)
            if resp.status_code != 200:
                print(f"[AVISO] Status {resp.status_code} em {url}. Pulando gênero.")
                break

            soup = BeautifulSoup(resp.text, "html.parser")
            links_unicos = list(dict.fromkeys(extrair_links(soup)))
            if not links_unicos:
                print(f"[INFO] Fim dos resultados em {genero} na página {pagina}.")
                break

            for link in links_unicos:
                registros.append({
                    "genero_busca": genero,
                    "pagina": pagina,
                    "url": f"https://www.metacritic.com{link}",
                })

            print(f"[OK] {genero.upper()} | Pág. {pagina}: {len(links_unicos)} URLs coletadas")
            time.sleep(1.5)

        except requests.RequestException as e:
            print(f"[ERRO] Falha de conexão em {url}: {e}")
            time.sleep(3)

    return registros


def escrever_urls(registros: list[dict[str, object]]) -> None:
    """Salva os registros de URLs no CSV configurado."""
    with open(URLS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["genero_busca", "pagina", "url"])
        writer.writeheader()
        writer.writerows(registros)


def main() -> None:
    """Executa a coleta de URLs para todos os gêneros configurados."""
    session = criar_sessao()
    registros: list[dict[str, object]] = []

    for genero in GENEROS:
        registros.extend(coletar_genero(session, genero))

    escrever_urls(registros)
    print(f"\nConcluído! Total de entradas salvas em {URLS_CSV}: {len(registros)}")


if __name__ == "__main__":
    main()