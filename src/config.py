"""
Configuração centralizada de diretórios e arquivos do pipeline.
Garante que os scripts funcionem independentemente do diretório de execução.
"""

from pathlib import Path
from typing import Final

# O diretório raiz é calculado a partir de src/ para manter o pipeline portável.
ROOT_DIR: Final[Path] = Path(__file__).resolve().parents[1]

DATA_RAW_DIR: Final[Path] = ROOT_DIR / "data" / "raw"
DATA_PROCESSED_DIR: Final[Path] = ROOT_DIR / "data" / "processed"
FIGURES_DIR: Final[Path] = ROOT_DIR / "reports" / "figures"

for directory in (DATA_RAW_DIR, DATA_PROCESSED_DIR, FIGURES_DIR):
    directory.mkdir(parents=True, exist_ok=True)

URLS_CSV: Final[Path] = DATA_RAW_DIR / "urls_filmes.csv"
BRUTO_CSV: Final[Path] = DATA_RAW_DIR / "metacritic_bruto.csv"
LIMPO_CSV: Final[Path] = DATA_PROCESSED_DIR / "metacritic_limpo.csv"