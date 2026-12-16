# Roteiro da tarefa diária: carrossel do @rj.vant

Repositório: https://github.com/RJVANT-repo/rjvant-instagram (público). Roda todo dia às 7h numa tarefa na nuvem do Claude.

## Antes de começar (nuvem)

- `git pull` na branch `main`.
- Se não houver Chrome/Chromium: `pip install playwright && python -m playwright install --with-deps chromium`.
- Se `gerador/cache-fotos` não existir, tudo bem: as fotos são baixadas na hora.

Leia antes `ESTRATEGIA-INSTAGRAM.md` (posicionamento, séries, visual, regras) e `VIRALIZACAO.md` (gancho, estrutura, linguagem). Use os três `pautas/exemplo-*.json` como modelo de qualidade e de formato.

## Passos

1. **Ver o dia.** Data de hoje e série do dia (tabela da estratégia). Leia `historico.md` para não repetir tema dos últimos 30 dias nem fórmula de capa dos últimos 7.
2. **Pesquisar.** 3 a 5 buscas na web. Em dia de notícia: últimas 48 horas sobre Rio + clima, prédios, condomínio, obras, segurança em altura, drones. Em dia de dados: um número forte e verificável (Wikipedia, IBGE, Alerta Rio, INMET, prefeitura, imprensa séria). Anote a fonte e a data de cada número. Se a página oficial não abrir (gov.br costuma bloquear robôs), só use o número se ele aparecer igual em pelo menos duas fontes sérias, e avise no fim que ele não foi conferido na página oficial.
3. **Definir o gancho e o alvo de envio.** Para quem a pessoa vai mandar o post? Escreva 5 capas possíveis e escolha a que dá mais vontade de arrastar (lacuna de curiosidade, número surpreendente ou contradição). Até 10 palavras, com o trecho principal em `*amarelo*`.
4. **Buscar fotos.** `cd gerador && python3 buscar_fotos.py "termo em inglês ou português" --n 12`. Abra a `folha.png` gerada, escolha as mais bonitas e nítidas e copie `url` e `credito` do `opcoes.json`. Prefira fotos do próprio Rio. Use outra busca se nada prestar. Nunca use foto sem licença livre. O buscador procura primeiro no Wikimedia Commons (fotos de 2400 px) e só completa com o Openverse (Flickr, 1024 px, mais borrado) se faltar. Prefira fotos com `tamanho` de 2000 px ou mais no lado maior; foto pequena fica borrada no Instagram. Espere 1 minuto entre buscas. Evite repetir fotos de posts anteriores.
5. **Escrever a pauta** em `pautas/AAAA-MM-DD-tema-curto.json`:
   - 7 a 8 slides: `capa` → slide 2 que já entrega a primeira resposta → miolo com `dado`, `barras`, `foto`, `texto` ou `comparacao` → `cta`.
   - Variar os tipos: pelo menos 1 `dado` ou `barras` e pelo menos 3 slides com foto.
   - Texto de no máximo 40 palavras por slide. Títulos curtos.
   - `fonte` em todo slide com número de fora. Links completos em `fontes`.
   - `cta` com 3 ações (Comenta / Manda / Segue ou Salva) e uma foto de fundo.
   - `legenda`: primeira linha repete o gancho, 3 a 5 linhas, pergunta e "manda pro...". 3 a 5 `hashtags`, sempre com `rioemdados` nos dias da série.
   - `musica`: clima e 2 a 3 termos de busca.
   - Português do Brasil, sem travessão.
6. **Conferir as regras:** nada inventado sobre a RJ VANT; nada de Beira-Rio, Porto Alegre ou 1.500 m²/dia; sem marca ou modelo do drone; não dizer que o drone limpa prédio de qualquer altura.
7. **Gerar:** `cd gerador && python3 gerar.py --nuvem ../pautas/<arquivo>.json` (no Mac do Eric: `--icloud --hoje`). Isso substitui a pasta `hoje/` pelo post do dia.
8. **Revisar** `saidas/<pasta>/previa.jpg` (ou `previa.png`) e cada slide: texto cortado, foto ruim ou pixelada, slide vazio, erro de português, número sem fonte. Corrija e gere de novo.
9. **Não publicar.** Quem publica é o Eric, pelo celular. Não faça login, não crie contas, não conecte apps.
10. **Registrar** uma linha em `historico.md`: data, série, tema, fórmula de capa, pasta.
11. **Entregar:** `git add pautas hoje historico.md && git commit -m "Post do dia AAAA-MM-DD: tema" && git push origin main`. Confira que o push deu certo: é daí que o iPhone baixa os slides. Não suba a pasta `saidas/`.
