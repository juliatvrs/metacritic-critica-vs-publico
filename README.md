# Análise Comparativa entre Crítica Especializada e Público no Metacritic

Pipeline completo de **Web Scraping**, **higienização de dados** e **análise estatística exploratória** desenvolvido para investigar padrões de convergência e divergência entre avaliações da crítica especializada (*Metascore*) e do público geral (*User Score*) no portal Metacritic.

## Estrutura do Repositório

```text
metacritic-critica-vs-publico/
├── data/
│   ├── raw/                     # Dados originais coletados via Web Scraping
│   │   ├── urls_filmes.csv
│   │   └── metacritic_bruto.csv
│   └── processed/               # Base higienizada e padronizada (606 obras válidas)
│       └── metacritic_limpo.csv
├── reports/
│   └── figures/                 # Visualizações exportadas em 300 DPI
│       ├── notas_por_genero.png
│       ├── divergencia_por_genero.png
│       ├── notas_por_duracao.png
│       └── sazonalidade_trimestral.png
├── src/                         # Código-fonte modularizado
│   ├── config.py                # Gerenciamento centralizado de diretórios
│   ├── coletarUrls.py           # Etapa 1: Mapeamento de URLs por gênero
│   ├── coletarDetalhes.py       # Etapa 2: Extração de metadados (JSON-LD + regex)
│   ├── limparDados.py           # Etapa 3: Limpeza, conversão de escalas e filtros
│   └── gerarAnalises.py         # Etapa 4: Estatísticas descritivas e figuras
├── .gitignore
├── requirements.txt
└── README.md
```

## Como Executar

1. **Clone o repositório e acesse a pasta do projeto:**
   ```bash
   git clone https://github.com/juliatvrs/metacritic-critica-vs-publico.git
   cd metacritic-critica-vs-publico
   ```

2. **Crie e ative o ambiente virtual:**
   ```bash
   python -m venv .venv
   # Linux/macOS:
   source .venv/bin/activate
   # Windows:
   .venv\Scripts\activate
   ```

   O projeto requer **Python 3.10 ou superior**.

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute o processamento e a geração dos gráficos:**
   ```bash
   python src/limparDados.py
   python src/gerarAnalises.py
   ```
   *(Nota: as etapas de coleta `coletarUrls.py` e `coletarDetalhes.py` são opcionais, pois os dados brutos já estão versionados em `data/raw/`).*

## Principais Resultados ($N = 606$ filmes)

* **Divergência por Gênero:** Obras de *Documentary* (`75.2` vs. `69.5`) e *Drama* (`65.4` vs. `62.5`) recebem notas significativamente maiores da crítica, enquanto *Action* (`56.6` vs. `58.7`) e *Comedy* (`60.9` vs. `61.2`) apresentam preferência média do público.
* **Polarização Oculta:** Gêneros com médias próximas ao empate, como *Sci-Fi* (`+0.11` pts), apresentam alta dispersão interna: 36,1% dos filmes divergem em mais de 10 pontos entre crítica e audiência.
* **Duração e Sazonalidade:** A duração apresenta correlação positiva fraca com ambas as avaliações ($r = 0.173$ para crítica e $r = 0.200$ para público). Já o volume de lançamentos cresce 68,6% do 1º ao 4º trimestre (`105` para `177` filmes), mantendo estabilidade nas notas médias.

## Visualizações Geradas

| Comparação por Gênero | Consenso vs. Polarização |
| :---: | :---: |
| ![Comparação Crítica e Público](reports/figures/notas_por_genero.png) | ![Divergência por Gênero](reports/figures/divergencia_por_genero.png) |

| Impacto da Duração | Sazonalidade Trimestral |
| :---: | :---: |
| ![Duração vs Avaliação](reports/figures/notas_por_duracao.png) | ![Sazonalidade](reports/figures/sazonalidade_trimestral.png) |

## Uso de Inteligência Artificial no Desenvolvimento

Ferramentas de IA foram utilizadas como apoio ao desenvolvimento deste projeto:

* **Gemini:** apoio inicial na estruturação do pipeline de *web scraping*, na elaboração e revisão de expressões regulares específicas do Metacritic e na organização da extração de metadados.
* **GitHub Copilot:** apoio na refatoração modular seguindo princípios de *Clean Code*, em ajustes de legibilidade e tipagem dos scripts em Python e no refinamento estético dos gráficos com Matplotlib e Seaborn.
* **Uso conjunto:** revisão da consistência entre scripts, dados versionados e documentação do README.

Exemplos resumidos de prompts utilizados incluem: “estrutura um pipeline procedural em Python para coletar URLs por gênero”, “crie uma expressão regular para extrair duração em horas e minutos do HTML”, “refatore `main()` em funções auxiliares sem alterar cálculos ou saídas” e “documente, de forma concisa, as regras de normalização e consenso”.

A definição metodológica, a interpretação dos resultados, a execução do pipeline e a validação dos dados foram conduzidas pela autoria do trabalho. As sugestões das ferramentas de IA foram revisadas, adaptadas e testadas pelos autores antes da integração ao repositório.

## Contexto Acadêmico

Projeto desenvolvido como trabalho prático da disciplina optativa de **Mineração de Dados**, do curso de **Engenharia da Computação** da **Universidade do Estado de Minas Gerais (UEMG)**.