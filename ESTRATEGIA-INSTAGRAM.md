# Instagram @rj.vant: carrossel diário

Versão 2, 16/12/2026. Feito pelo Claude a pedido do Eric.

## Em uma frase

Todo dia de manhã o Claude pesquisa a notícia ou o dado do dia, escreve e desenha um carrossel no estilo "Rio em Dados" (fotos bonitas, números grandes, gancho forte) e deixa tudo pronto no iPhone. O Eric só escolhe a música e aperta publicar.

## 1. Posicionamento: um perfil que dá vontade de seguir

O @rj.vant não fala só de limpeza. Ele vira **o perfil que explica o Rio vertical em dados**: prédios, fachadas, clima, cidade, drones e tecnologia. A pessoa segue porque todo dia aprende algo curioso e verdadeiro sobre a cidade. A RJ VANT aparece como quem entende do assunto e resolve a fachada sem ninguém pendurado.

Séries fixas (o nome aparece no topo da capa, para criar hábito):
- **Rio em Dados**: rankings, recordes, números da cidade e dos prédios.
- **Notícia do dia**: o fato com fonte e o que ele muda para o seu prédio.
- **Bastidores do drone**: como funciona, curiosidades, tecnologia.
- **Guia do síndico**: checklist, orçamento, autovistoria.

## 2. Identidade visual (versão 2, editorial)

Inspirada no que fazem as contas de dados que mais crescem (The Economist e Nexo usam um modelo fixo e reconhecível, com fonte em todo gráfico) e na pesquisa de cor.

| Item | Padrão |
| --- | --- |
| Fundo | Quase preto azulado `#07111F`, para foto e número saltarem |
| Cor de atenção | **Amarelo `#FFD23F`** no gancho, nos números e no botão "Arrasta" |
| Cor da marca | Ciano `#22C7F0`, em detalhes (rótulos pequenos) |
| Títulos | Saira Condensed extra negrito, grande, frase normal |
| Texto | IBM Plex Sans (a fonte do site) |
| Capa | Foto bonita ocupando o topo, degradê para o escuro, nome da série em amarelo, título enorme, botão amarelo "Arrasta →" |
| Topo dos slides | Barrinha de progresso (sem logo) |
| Dados | Número gigante em amarelo, gráfico de barras simples, **fonte em todo slide de dado** |
| Logo | **Só no último slide**, com "Todo dia um dado sobre o Rio, prédios e drones" |
| Fotos | Fotos reais e bonitas com licença livre (Flickr e Wikimedia pelo Openverse), crédito pequeno no canto |

**Por que amarelo:** em estudos de atenção visual, vermelho e amarelo aparecem entre as cores que mais chamam o olhar, e o efeito mais forte vem do **contraste**. Um estudo com rastreamento do olhar achou o ciano como a cor **menos** fixada. Por isso o ciano ficou só como cor da marca e o amarelo sobre o fundo escuro virou a cor do gancho. O vermelho fica reservado para alerta (risco, perigo), para não cansar.

Fontes: [estudo de saliência de cor (EPFL)](https://infoscience.epfl.ch/server/api/core/bitstreams/83a44c9c-0699-49a7-8ca0-ada16f4d1dda/content), [rastreamento do olhar e cor](https://vgg.fiit.stuba.sk/color-saliency/), [vermelho e atenção (estudo de ERP)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4413730/), [revisão sobre cor e psicologia](https://pmc.ncbi.nlm.nih.gov/articles/PMC4383146/), [The Economist no Instagram](https://medium.com/economist-group-media/how-instagram-helps-the-economist-to-reach-a-new-generation-fbc0fd1bfb37), [Nexo: equipe de gráficos](https://www.nexojornal.com.br/grafico/2025/01/10/como-funciona-equipe-graficos-nexo).

Imagens permitidas:
- Fotos com licença livre para uso comercial (CC0, domínio público, CC BY, CC BY-SA). O buscador só traz essas e o crédito vai no slide.
- Recortes do drone dos carrosséis que a RJ VANT já publicou (`gerador/assets`).
- Fotos próprias que o Eric aprovar.
- Nunca imagem de IA apresentada como foto real de serviço da RJ VANT.

## 3. Estratégia editorial

Tom: carioca, direto, curioso. Segunda pessoa. Sem "soluções inovadoras". Sem travessão.

| Dia | Série | Exemplo |
| --- | --- | --- |
| Seg | Rio em Dados | O prédio mais alto do Rio não fica no Centro |
| Ter | Notícia do dia | Choveu como não chovia há 29 anos |
| Qua | Bastidores do drone | 5 coisas que ninguém te conta sobre lavar prédio com drone |
| Qui | Guia do síndico | O que pedir no orçamento da fachada |
| Sex | Notícia do dia | Lei, obra, clima, acidente em altura, novidade de drone |
| Sáb | Rio em Dados | Prédios históricos, bairros, recordes |
| Dom | Drones pelo mundo | Usos curiosos de drone puxando para a fachada |

Como encaixar a notícia: o fato com fonte e data → o que muda para o seu prédio → o que fazer → a RJ VANT só no fim. Se nenhuma notícia tiver ligação honesta, usar a série fixa.

Regras que não podem ser quebradas:
- Não inventar números, clientes, obras, certificações ou resultados da RJ VANT.
- Não usar os vídeos do Beira-Rio e de Porto Alegre nem o número de 1.500 m² por dia.
- Não citar marca nem modelo do drone.
- Não dizer que o drone limpa prédio de qualquer altura.
- Todo número de fora com fonte e data no slide.

Manual completo de viralização: `VIRALIZACAO.md`.

## 4. Como publicar

O que a pesquisa mostrou:
- **Nenhum app oficial publica carrossel com música sozinho.** API do Instagram, Buffer, Later, Metricool, Publer, Composio e Contentdrips publicam carrossel, mas sem música. A música só entra pelo app do Instagram no celular.
- **Nenhuma ferramenta consegue colocar um post nos rascunhos do app do Instagram.** Os rascunhos ficam guardados só no celular.
- A única biblioteca que põe música automaticamente (instagrapi) é não oficial. O Eric decidiu não usar.

Caminho escolhido: **o Claude prepara tudo, o Eric só escolhe a música e publica.**

1. Todo dia, depois da rotina das 7h, os slides do dia ficam no iCloud Drive, em **RJ VANT Instagram/HOJE** (slides em JPG, legenda e sugestão de música).
2. No iPhone, um atalho chamado "Post RJ VANT" (configuração única, passo a passo abaixo):
   - salva os slides no álbum "RJ VANT" das Fotos;
   - copia a legenda;
   - abre o Instagram.
3. No Instagram: **+** → **Post** → selecionar vários → tocar nos slides em ordem (são as fotos mais recentes) → **música** → colar a legenda → **Compartilhar**. Cerca de 1 minuto.
4. Opcional: uma automação do iPhone avisa todo dia ao meio-dia "Post do dia pronto".

### Atalho "Post RJ VANT" (montar uma vez no app Atalhos do iPhone)

1. **Obter conteúdo da pasta**: iCloud Drive › RJ VANT Instagram › HOJE.
2. **Filtrar arquivos**: tipo é imagem; ordenar por nome, A a Z.
3. **Salvar no álbum de fotos**: álbum "RJ VANT".
4. **Obter arquivo**: RJ VANT Instagram/HOJE/legenda.txt → **Obter texto da entrada** → **Copiar para a área de transferência**.
5. **Abrir app**: Instagram.

O Claude pode montar esse atalho junto com o Eric pelo Mac (o app Atalhos sincroniza com o iPhone), se ele quiser.

## 5. Rotina diária

- Todo dia às 7h roda a tarefa agendada "Carrossel diário RJ VANT" neste Mac (precisa estar ligado e com o app do Claude aberto).
- Ela segue `ROTINA-DIARIA.md`: pesquisa, escreve a pauta, busca fotos, gera os slides, revisa e deixa na pasta HOJE.
- Nada é publicado pelo Claude. Quem publica é o Eric.

## 6. Arquivos

- `VIRALIZACAO.md`: regras de gancho, estrutura, linguagem e cor.
- `ROTINA-DIARIA.md`: o roteiro que a tarefa agendada segue.
- `gerador/gerar.py`: desenha os slides a partir da pauta.
- `gerador/buscar_fotos.py`: busca fotos com licença livre e monta uma folha para escolher.
- `pautas/`: texto de cada carrossel. `pautas/v1-antigos`: primeira versão, no visual antigo.
- `saidas/`: slides, prévia, legenda, música sugerida, créditos e fontes.
- `historico.md`: o que já foi feito, para não repetir.
