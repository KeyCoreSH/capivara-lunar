# Capivara Lunar • Missão Artemis-Capivara

[**Explorar o jogo e as miniaturas 3D**](https://keycoresh.github.io/capivara-lunar/) · [Kit em A4](https://keycoresh.github.io/capivara-lunar/arquivos/jogo-a4.zip) · [Kit completo](https://keycoresh.github.io/capivara-lunar/arquivos/capivara-lunar.zip)

![Heloísa, Luna e Gustavo na superfície lunar](site/arte/capa.webp)

**2 a 4 pessoas • 30 a 45 minutos estimados • Edição de mesa 1.0**

Heloísa trabalha nas minas da Lua e escreve seus primeiros cordéis olhando para a Terra. Agora ela, Gustavo, Luna e Ricardo disputam a partida do Artemis-Capivara. Visite a Estufa, a Mineração, a Caverna dos Cristais e o Observatório. O primeiro a montar o foguete, voltar à Base e passar no teste de lançamento leva a célula de Hélio-3.

## Comece em papel

1. Imprima o [tabuleiro](site/imprimir/tabuleiro.pdf) em quatro A4 a 100%. Junte A e B acima de C e D. Também há uma [página única para gráfica](site/imprimir/tabuleiro-inteiro.pdf) de 348 × 348 mm.
2. Imprima as páginas 1 a 4 do [baralho](site/imprimir/cartas.pdf). Os versos opcionais, nas páginas 5 a 8, podem ser colados depois do recorte. Separe as 4 missões e as 4 habilidades. Embaralhe os 24 Cordéis.
3. Recorte os peões, os 16 módulos, as 30 Energias e a célula na [folha de fichas](site/imprimir/fichas.pdf). Separe um dado comum ou abra o dado no site.
4. Escolham peões diferentes e comecem na Base com 2 Energias cada. Consultem o [manual de regras](site/imprimir/regras.pdf) na mesa.

São 9 folhas sem o manual ou 13 com versos. As regras complementares da edição 1.0 estão identificadas na última página do manual. O mapa de 37 posições é uma adaptação jogável da arte conceitual. A duração e o equilíbrio precisam ser confirmados em partidas.

## Monte a versão 3D

| Material | Onde encontrar |
| --- | --- |
| 4 peões, 3 aliados e 5 NPCs | [STL e GLB dos personagens](site/modelos/personagens) |
| Tabuleiro de 21 partes, 4 marcos, foguete, célula, dado e energia | [Modelos de peças](site/modelos/pecas) |
| Mesa 01 com suportes para Bambu Lab A2L | [Abrir como projeto 3MF](site/mesas/01-peoes.3mf) |
| Geometria para outros perfis, em 256 × 256 mm | [Mesa 01 universal](site/universal/01-peoes.3mf) e [mesas 02 a 13](site/mesas) |
| Quantidades, ajustes e encaixes | [Guia ilustrado](site/imprimir/montagem.pdf) e [instruções em texto](site/modelos/pecas/Montagem.md) |

Reserve cerca de 73 × 73 cm para o tabuleiro. Os 41 desenhos em STL resultam em 77 peças para quatro pessoas, mais 8 figuras opcionais. As 13 mesas contêm as 85 unidades. Cada STL está em milímetros e os GLB em cores mostram o acabamento de referência. As miniaturas têm base de 30 mm e alturas de 46,2 a 59,1 mm.

**No Bambu Studio, abra a mesa 01 como projeto** para carregar o perfil A2L, bico de 0,4 mm, camada de 0,12 mm, PETG genérico e placa PEI texturizada. Os suportes em árvore automáticos podem se apoiar também nas peças. Confira o material e fatie antes de imprimir. A mesa não inclui trajetórias de impressão.

Para outra máquina, escolha a mesa 01 da pasta `universal`, ative os suportes em árvore e desmarque “Somente na placa de construção”. Restringir os apoios à mesa deixou duas áreas de Luna sem suporte no teste. Imprima apenas uma das duas versões da mesa 01.

Os arquivos passaram por checagens de malha e fatiamento individual. São protótipos sem validação física dos encaixes, da resistência ou do equilíbrio do dado. Comece por uma Estrela, uma trilha A, a base e o propulsor. A célula entra pela parte inferior do foguete e fica apoiada na mesa.

## Desenvolvimento

O site é estático e os modelos, PDFs e o visualizador compilado estão neste repositório. A publicação do GitHub Pages usa apenas a pasta `site`. O fluxo de CI verifica os formatos e a contagem das peças, empacota os downloads e executa os testes. Os ZIP são gerados no build e têm [somas SHA-256](https://keycoresh.github.io/capivara-lunar/arquivos/SHA256SUMS.txt).

```sh
python3 scripts/pacotes.py
node --test scripts/testes.mjs
python3 -m http.server 8080 --directory site --bind 127.0.0.1
```

Abra [localhost na porta 8080](http://localhost:8080). Para alterar o visualizador Three.js, use `npm ci` e `npm run build`. As fontes Baloo 2 e Nunito estão acompanhadas das licenças OFL. A licença de Three.js está em [site/lib](site/lib/three-LICENSE.txt).

### Recriar os materiais

Use Python 3.12 com as dependências de `requirements.txt`, Node.js e Blender 5.3. Na raiz do projeto, execute em ordem os geradores dos itens alterados.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/personagens.py
python scripts/componentes.py
python scripts/mesas.py
python scripts/mesas.py --check
python scripts/bambu.py
blender --background --python scripts/previas.py
python scripts/manuais.py
python scripts/pacotes.py
```

O gerador `scripts/bambu.py` usa o Bambu Studio instalado para transformar a mesa 01 universal no projeto da A2L. A versão publicada já está pronta para abrir.

O gerador opcional `scripts/impressos.py` recria os quatro PDFs de recorte usando o pacote de artes original fornecido à produção. Defina `CAPIVARA_PACOTE` com o caminho local do pacote e execute-o antes de gerar os ZIP. As pranchas-fonte e a bíblia de produção ficam fora do repositório.

A edição de tabuleiro segue os personagens do pacote do jogo, incluindo Ricardo como macaco-prego. As miniaturas são interpretações próprias com aro aberto. A capa foi ilustrada com ImageGen a partir do elenco de referência. As prévias das peças foram renderizadas no Blender com os mesmos GLB disponíveis para download.
