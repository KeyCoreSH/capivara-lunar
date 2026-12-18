# Missão Artemis-Capivara · Guia de montagem

Reserve uma área de **73 × 73 cm** para o tabuleiro, mais espaço para cartas, fichas e foguetes. Há 29 desenhos em STL nesta pasta. Imprima as quantidades abaixo. Um único dado atende de duas a quatro pessoas.

## Peões no Bambu Studio

Abra `mesas/01-peoes.3mf` como projeto na A2L. A mesa inclui Heloísa, Gustavo, Luna e Ricardo. Ela usa bico de 0,4 mm, camada de 0,12 mm, PETG genérico, placa PEI texturizada e suportes em árvore automáticos com limite de 20°. Confira o material e a prévia antes de imprimir.

Em outra máquina, carregue `universal/01-peoes.3mf`, escolha o seu perfil, habilite os suportes em árvore e desmarque “Somente na placa de construção”. A geometria dos peões é a mesma. Imprima apenas uma versão.

## Lista de impressão

| Arquivo STL | Quantidade | Dimensões aproximadas em mm |
| --- | --- | --- |
| `base-central` | 1 | 163 × 163 × 8,8 |
| `estrela` | 4 cópias | 53 × 46 × 5,2 |
| `orbita-*` | 1 de cada setor, 4 no total | 123 × 123 × 5,2 |
| `trilha-a-*` e `trilha-b-*` | 1 par por setor, 8 no total | 52 × 94 × 5,2 cada |
| `missao-*` | 1 de cada setor, 4 no total | 90 × 88 × 5,4 |
| `marco-*` | 1 de cada setor, 4 no total | Ø34 × 22,4 a 35,1 |
| `energia` | 30 | 20 × 17,6 × 3,2 |
| `dado` | 1 | 22 × 22 × 22 |
| `celula` | 1 para a mesa | Ø11 × 18 |
| `foguete-1-base`, `foguete-2-propulsor`, `foguete-3-cabine`, `foguete-4-ogiva` | 1 conjunto por pessoa | 97,2 de altura quando montado |

Para quatro pessoas, são **73 peças desta pasta**. Acrescente os quatro peões de Heloísa, Gustavo, Luna e Ricardo e o baralho de 32 cartas. Os outros personagens são opcionais.

## Como imprimir

- Importe os STL em **milímetros**, a 100%, com a face plana já voltada para a mesa. Os GLB em cores servem de referência visual. Para reproduzir as cores, use a pintura por faces no fatiador ou pinte as peças prontas.
- Comece com uma Estrela, uma trilha A, a base do foguete e um propulsor. Teste os encaixes antes de repetir o lote. Confira se as primeiras camadas ficaram sem rebarbas.
- Para tabuleiro e fichas, experimente PLA, bico de 0,4 mm, camada de 0,20 mm e preenchimento giroide de 10%. As trilhas foram desenhadas para impressão com a face dos símbolos voltada para cima.
- Para marcos, foguete, célula e dado, use camada de 0,12 mm como ponto de partida. Confira as pontes e saliências na prévia do fatiador, principalmente nas aletas e na escavadeira. Se precisar, use suportes em árvore a partir da mesa. Mantenha limpas as cavidades e as fendas dos conectores do foguete.
- A cúpula da Estufa integra o marco em uma única peça. Para variar o acabamento, experimente PETG translúcido verde no marco e turquesa na célula com um perfil do próprio material. Refaça o teste de encaixe se trocar o filamento.

## Monte as 21 peças do tabuleiro

1. Ponha a Base no centro, com o símbolo de folhas voltado para o norte. Os quatro discos formam **uma única casa de Base**. A Lua central é decorativa.
2. Encaixe uma Estrela em cada saída da Base. Os dois recortes diagonais apontam para fora, onde entram os arcos. A folga nominal entre bordas é de 0,28 mm. Introduza as peças por cima.
3. Ligue cada Estrela à seguinte, no sentido horário, com a órbita nomeada pelo setor de partida. A órbita tem três casas, uma do setor de origem, um raio e uma do próximo setor.
4. Saindo de cada Estrela em direção à borda da mesa, coloque a trilha A, a trilha B e o hexágono de missão daquele setor. O caminho passa pelo símbolo do setor, pelo raio, pela cratera e pelo símbolo do setor de novo antes de chegar à missão.
5. Assente o pé de cada marco no rebaixo de Ø34,5 mm do hexágono de missão. O círculo com o símbolo do setor fica livre para o peão.

| Direção | Setor | Símbolo | Marco | Módulo conquistado |
| --- | --- | --- | --- | --- |
| Norte | 1 · Estufa, verde | Folhas | Cúpula | Base e aletas |
| Leste | 2 · Mineração, turquesa | Engrenagem | Escavadeira | Propulsor |
| Sul | 3 · Cristais, lilás | Cristal | Conjunto de cristais | Cabine |
| Oeste | 4 · Observatório, dourado | Planeta com anel | Telescópio | Ogiva |

O conjunto tem 37 posições, contando a Base como uma só. Consulte `tabuleiro.glb` para conferir a montagem.

## Monte o foguete

Cada jogador reserva os módulos conforme conclui as missões. Monte de baixo para cima, em ordem numérica. Para encaixar dois módulos, alinhe o colar dividido da peça inferior com o alojamento da superior e pressione pelo eixo do foguete, sem torcer as aletas. O colar tem Ø12 mm e a entrada cilíndrica mede Ø12,5 mm. A folga radial de 0,25 mm permite que o ressalto flexível alcance a canaleta. Se houver muita resistência, pare e confira a calibração antes de repetir.

Ao vencer a missão final, introduza a célula de Hélio-3 pela abertura **sob a base**, apoiando-a até o foguete voltar à mesa. A célula fica dentro da tubeira, sem trava própria. Para recuperá-la, levante o foguete sobre a mão. Se necessário, destaque a base e empurre a célula pelo furo central do colar.

## Verificação do protótipo

Os 29 STL foram reabertos como sólidos fechados, com uma parte conectada por arquivo. A montagem digital passou no teste de interferência entre peças. Os arquivos foram fatiados individualmente no Bambu Studio 02.09.02.65 com perfil A1, bico de 0,4 mm e PLA Basic. Ainda falta testar o ajuste das peças, a resistência dos encaixes e o equilíbrio do dado em impressão física. O dado é recreativo.
