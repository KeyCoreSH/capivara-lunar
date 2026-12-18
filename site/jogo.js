export const personagens = [
 ['heloisa','Heloísa','Capivara poetisa','Caderno de Cordel','Ao comprar um Cordel, olhe uma carta a mais. Escolha uma e descarte as demais.','#c0a8ff','#503d94'],
 ['gustavo','Gustavo','Coelho engenheiro','Engenhoca Improvisada','Uma vez por turno, gaste 1 Energia para aumentar ou reduzir o número do dado em 1.','#ffb982','#974027'],
 ['luna','Luna','Robô navegadora','Propulsão Econômica','Se terminar o movimento na casa de outro peão, receba 1 Energia.','#74f6eb','#146976'],
 ['ricardo','Ricardo','Macaco-prego astronauta','Salto de Baixa Gravidade','Você pode saltar crateras e casas ocupadas sem contar essas casas no movimento.','#9ecaff','#3055a5'],
 ['ze-das-estrelas','Zé das Estrelas','Tatu astrônomo','Rota das Estrelas','Zé lê as constelações com Cléo no Observatório. Sua bússola permite escolher o valor do dado de movimento.','#ffd180','#866032'],
 ['mimi','Mimi','Garça mensageira','Correio Expresso','A bolsa de Mimi leva cartas por toda a Lua. Com o Cordel dela, pague 4 Energias para concluir a missão do setor à distância.','#9af6fb','#227286'],
 ['estela','Estela','Capivara cordelista','Memórias da Terra','Avó de Heloísa, guarda no livro de cordel as histórias que a neta leva para a Lua. É uma figura de coleção.','#ffbbde','#873975'],
 ['dona-florinda','Dona Florinda','Preguiça botânica','Colheita da Estufa','Na Estufa Lunar, Dona Florinda pesquisa sementes que podem germinar longe da Terra. Complete sua missão para ganhar a base do foguete.','#bce9a1','#286842'],
 ['toni','Toni Faísca','Tamanduá soldador','Motor da Escavadeira','Na Mineração, Toni precisa da sua ajuda para recuperar o motor. A recompensa é o propulsor.','#ffbb94','#9d4937'],
 ['caju','Caju','Gato-maracajá cartógrafo','Mapa Subterrâneo','Caju explora fendas nas crateras. O mapa dele revela uma passagem para o lado oposto do tabuleiro.','#ffdb78','#8f5726'],
 ['professor-boto','Professor Boto','Boto cientista','Eco dos Cristais','O professor estuda como os cristais ressoam. Ajude na pesquisa e receba a cabine do foguete.','#fdc5df','#8c497d'],
 ['cleo','Cléo','Arara-azul operadora','Rota das Estrelas','Cléo cuida das comunicações da Base. Trabalhe com ela e Zé no Observatório para conseguir a ogiva.','#8cd8ff','#245197']
]
export const setores = [
 ['estufa','Estufa Lunar','Base e aletas','Dona Florinda','#9ddeae'],
 ['mineracao','Área de Mineração','Propulsor','Toni Faísca','#62dede'],
 ['cristais','Caverna dos Cristais','Cabine','Professor Boto','#cdb1fa'],
 ['observatorio','Observatório','Ogiva','Zé das Estrelas e Cléo','#ffcf68']
]
export const pecas = [
 ['tabuleiro','Tabuleiro modular','21 peças','37 casas','O tabuleiro montado ocupa cerca de 73 × 73 cm. Conecte as quatro Estrelas à Base, feche a órbita e monte as trilhas de cada setor.'],
 ['foguete','Artemis-Capivara','Foguete modular','4 módulos por pessoa','Monte a base com aletas, o propulsor, a cabine e a ogiva. No fim da partida, encaixe a célula de Hélio-3 pela parte de baixo.'],
 ['celula','Célula de Hélio-3','Combustível','Uma por partida','Reserve a célula para o primeiro foguete que passar no teste de lançamento.'],
 ['dado','Dado lunar','D6 de 22 mm','Seis faces','Os números movem o peão. O raio dá 2 Energias e uma nova rolagem. A estrela dá um Cordel.'],
 ['energia','Energia Solar','Ficha de 20 mm','30 fichas','Cada jogador começa com 2 fichas. Pague com elas para ganhar impulso nas trilhas ou resgatar um módulo.'],
 ...setores.map(([id,nome,modulo,guia])=>['marco-'+id,nome,'Marco de missão',guia,'Coloque a miniatura na área reservada ao lado da casa de Missão. Recompensa do setor • '+modulo+'.'])
]
export function grupo(i){return i<4?0:i<7?1:2}
export const regras = [
 ['Prepare a expedição',[
  '<strong>Objetivo.</strong> Conquiste os quatro módulos do seu foguete, volte à Base com pelo menos 5 Energias e passe no teste de lançamento. Quem acoplar a única célula de Hélio-3 vence.',
  '<strong>Para jogar em papel,</strong> imprima o tabuleiro em quatro A4 a 100% e una os quadrantes A e B acima de C e D. Recorte as fichas e as quatro primeiras folhas de cartas. Os versos são opcionais. Separe um dado comum ou use o dado do site.',
  '<strong>Para jogar em 3D,</strong> use as mesmas cartas, as 21 peças do tabuleiro e quatro marcos. Separe um peão e um foguete desmontado por pessoa, 30 fichas, um dado e a célula. As oito figuras de apoio são opcionais.',
  '<strong>Distribuam os papéis.</strong> Cada pessoa escolhe um peão diferente, pega sua carta de habilidade e 2 Energias e começa na Base. Ponha as fichas restantes no banco. Deixe os módulos e a célula à vista.',
  '<strong>Separem as 32 cartas.</strong> Exponham as 4 missões junto aos setores. Deixem as 4 habilidades com os respectivos peões. Embaralhem apenas os 24 Cordéis e formem um monte fechado. Ninguém começa com Cordéis.',
  '<strong>Quem começa?</strong> Cada pessoa rola até obter um número. O maior começa. Quem empatar na liderança repete a disputa. Sigam em sentido horário.'
 ]],
 ['Role o dado e escolha a rota',[
  '<strong>De 1 a 4,</strong> avance esse número de casas conectadas em qualquer direção. A casa de partida não conta. Não visite a mesma casa duas vezes no turno. Resolva só a chegada.',
  '<strong>Raio (5 no dado comum).</strong> Ganhe 2 Energias e role de novo. Repita a cada raio. <strong>Estrela (6).</strong> Compre um Cordel e encerre o movimento sem andar nem ativar a casa atual.',
  '<strong>Saindo da Base,</strong> gaste um passo para chegar a qualquer Estrela. Entre duas Estrelas vizinhas, a órbita passa por uma casa do setor de origem, um raio e uma casa do setor de destino.',
  '<strong>Da Estrela para a Missão,</strong> conte setor, raio, cratera, setor e Missão. Na ponta da trilha, pare mesmo se sobrarem passos. No turno seguinte você pode voltar. Na Base também pode parar com passos sobrando.',
  '<strong>Peões podem dividir a casa.</strong> Se faltar espaço, deixe os demais ao lado. Quem terminar na mesma posição que outro jogador não o expulsa.'
 ]],
 ['Resolva a casa de chegada',[
  '<strong>Raio.</strong> Receba 1 Energia do banco. Essa casa não dá outra rolagem.',
  '<strong>Setor.</strong> Receba 1 Energia ou pague 1 para avançar mais duas casas e resolver a nova chegada. Use esse impulso só uma vez por turno. Se cair em outro setor, receba 1 Energia.',
  '<strong>Estrela.</strong> Compre 1 Cordel grátis ou pague 2 Energias para olhar 3, ficar com 1 e descartar as outras. Heloísa olha uma a mais em qualquer opção.',
  '<strong>Cratera.</strong> Uma tempestade de poeira faz você devolver 1 Energia, se tiver. Jogue Raízes Firmes na hora para se proteger.',
  '<strong>Missão.</strong> Você pode pagar o custo para receber o módulo do setor. Se faltar Energia, volte pela trilha no próximo turno ou pague ao começar outro turno ali, antes de rolar.',
  '<strong>Base.</strong> Com os quatro módulos, prepare o lançamento. Se ainda não puder lançar, pode permanecer nela e receber 1 Energia em vez de rolar no seu turno.',
  '<strong>Banco.</strong> Ninguém pode gastar fichas que não tem. Cada pessoa guarda até 7 Energias. Devolva ao banco o que passar de 7.'
 ]],
 ['Complete as quatro missões',[
  '<strong>Escolha a ordem.</strong> Pague 4 Energias ou 3 se descartar um Cordel da cor da missão. Pegue o módulo do seu foguete. Cada pessoa pode concluir cada missão uma vez. A carta de missão continua disponível para as demais.',
  '<strong>Verde • Colheita da Estufa.</strong> Ajude Dona Florinda na Estufa Lunar para receber a base com aletas.',
  '<strong>Turquesa • Motor da Escavadeira.</strong> Conserte o motor com Toni Faísca na Área de Mineração e ganhe o propulsor.',
  '<strong>Lilás • Eco dos Cristais.</strong> Explore a caverna com o Professor Boto para receber a cabine.',
  '<strong>Dourado • Rota das Estrelas.</strong> Encontre Zé das Estrelas e Cléo no Observatório para ganhar a ogiva.',
  '<strong>Montagem.</strong> Guarde módulos soltos até conseguir uni-los. De baixo para cima, encaixe base, propulsor, cabine e ogiva. Reserve a célula para o vencedor.'
 ]],
 ['Use sua habilidade e os Cordéis',[
  ...personagens.slice(0,4).map(([,nome,,poder,efeito])=>'<strong>'+nome+' • '+poder+'.</strong> '+efeito),
  '<strong>Uma carta por turno.</strong> Use um Cordel da mão pelo desconto ou pelo efeito e descarte-o. A defesa de Raízes Firmes é uma exceção. Você pode guardar cartas para mais tarde. Se o monte acabar, embaralhe o descarte. Se ambos acabarem, compre só o que estiver disponível.',
  '<strong>Quando jogar?</strong> Use os efeitos antes de rolar ou depois de resolver a casa. A Bússola e a Recarga vêm antes da rolagem. Some o Turbo a um movimento numérico antes de andar. Um deslocamento por carta substitui o dado se usado antes da rolagem. Resolva a chegada apenas para o jogador ativo. Não repita casas nem volte a acionar o impulso.',
  '<strong>Como identificar o setor?</strong> Use a cor ou o símbolo da trilha. A Estrela e a cratera pertencem ao ramo da sua missão. Na órbita, um raio fica entre dois setores e não pertence a nenhum. O Mapa do Caju gira a posição em 180° fora da Base. A Chave do Toni e o Correio da Mimi exigem 4 Energias para concluir a missão.'
 ]],
 ['Lance o foguete e vença',[
  '<strong>Com os quatro módulos montados e pelo menos 5 Energias,</strong> faça uma tentativa ao chegar à Base ou no início de um turno nela. As 5 Energias são um requisito, não um pagamento. Faça no máximo uma tentativa por turno, sem usar Cordéis no teste.',
  '<strong>Role até sair um número.</strong> Ignore raio e estrela nesta etapa. Com 4 ou mais, acople a célula de Hélio-3 à parte inferior do foguete e vença imediatamente.',
  '<strong>Se faltar impulso,</strong> gaste 2 Energias do seu saldo para somar 1 ao resultado uma vez. Gustavo também pode usar sua habilidade se ainda estiver disponível. Confira o mínimo de 5 antes da rolagem.',
  '<strong>Se falhar,</strong> permaneça na Base com seus módulos e encerre o turno. No próximo, tente de novo se tiver 5 Energias, descanse para ganhar 1 ou saia para coletar mais.',
  '<strong>Exemplo.</strong> Luna chega com 5 Energias. Tira estrela e rola de novo. Sai 3. Ela devolve 2 fichas para chegar a 4 e vence com 3 fichas restantes.'
 ]],
 ['Decisões desta edição de mesa',[
  'O guia de criação deixou algumas situações abertas. Para que todos joguem com a mesma regra, a edição 1.0 define a rota de 37 casas, a ordem inicial, as paradas nas pontas, o descanso na Base, o teto de 7 Energias e o limite de um impulso por turno.',
  'Também define o fim do movimento ao rolar estrela, a escolha paga entre três Cordéis, a tempestade nas crateras, o momento de usar cartas, o limite de um Cordel por turno e o tratamento de símbolos e bônus no lançamento.',
  'Estas escolhas são propostas para as primeiras partidas. A duração estimada de 30 a 45 minutos vem do projeto original. O equilíbrio das habilidades e a duração ainda precisam de testes de mesa.'
 ]]
]
export function interpretar(n,final){
 if(final)return n===4?'Lançamento autorizado! Acople a célula de Hélio-3.':n===3?'Gaste 2 Energias para chegar a 4 ou use a habilidade de Gustavo.':n===2?'Só Gustavo pode chegar a 4, combinando a habilidade com o bônus de 2 Energias.':'O foguete fica na Base. Tente de novo no próximo turno.'
 return n===6?'Estrela! Compre 1 Cordel e encerre o movimento.':n===5?'Raio! Receba 2 Energias e role novamente.':'Avance '+n+(n===1?' casa.':' casas.')
}
