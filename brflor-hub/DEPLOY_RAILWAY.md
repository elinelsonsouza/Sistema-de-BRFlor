# Como publicar o BRFlor Intelligence Hub — passo a passo (sem terminal)

Isso te dá um link de verdade (tipo `https://brflor-hub-production.up.railway.app`)
que você abre no navegador. Leva uns 10-15 minutos na primeira vez.

## Parte 1 — Colocar o código no GitHub

O Railway publica a partir de um repositório GitHub, então primeiro o código
precisa estar lá.

1. Acesse **https://github.com** e crie uma conta gratuita (se ainda não tiver).
2. Clique no **"+"** no canto superior direito → **"New repository"**.
3. Nome do repositório: `brflor-intelligence-hub`. Deixe como **Private**. Clique
   em **"Create repository"**.
4. Na página do repositório recém-criado, clique no link **"uploading an
   existing file"** (aparece no meio da página, no bloco "Quick setup").
5. **Extraia o zip** que te enviei no seu computador (clique com botão direito
   nele → "Extrair tudo").
6. Arraste a **pasta inteira `brflor-hub`** (ou todo o conteúdo dela) para a
   área de upload do GitHub.
7. Role até o final da página e clique em **"Commit changes"**.

Pronto — seu código está no GitHub.

## Parte 2 — Criar o projeto no Railway

1. Acesse **https://railway.app** e clique em **"Login"** → escolha **"Login
   with GitHub"** (mais simples, não precisa criar senha nova).
2. Autorize o Railway a acessar sua conta GitHub.
3. Clique em **"New Project"**.
4. Escolha **"Deploy from GitHub repo"** e selecione
   `brflor-intelligence-hub`.
5. O Railway vai tentar buildar automaticamente. **Antes de deixar ele
   terminar**, clique nos três pontinhos do serviço criado → **"Settings"**.
6. Em **"Root Directory"**, digite: `backend`
   (isso diz ao Railway onde está o Dockerfile).
7. Em **"Networking"**, clique em **"Generate Domain"** — isso cria seu link
   público (`https://algo.up.railway.app`).

## Parte 3 — Adicionar o banco de dados (Postgres)

1. Dentro do mesmo projeto no Railway, clique em **"+ New"** → **"Database"**
   → **"Add PostgreSQL"**.
2. Isso cria um segundo serviço no projeto (o banco). O Railway já sabe
   conectar os dois automaticamente.

## Parte 4 — Configurar as variáveis de ambiente da API

1. Clique no serviço da **API** (não no do Postgres) → aba **"Variables"**.
2. Clique em **"+ New Variable"** e adicione, uma de cada vez:

   | Nome | Valor |
   |---|---|
   | `DATABASE_URL` | clique em "Add Reference" → escolha o Postgres → `DATABASE_URL` |
   | `SECRET_KEY` | qualquer texto longo e aleatório, ex: `brflor-2026-chave-super-secreta-troque-depois` |
   | `OPENAI_API_KEY` | sua chave da OpenAI, se já tiver uma (pode deixar em branco por enquanto) |

3. Clique em **"Deploy"** (ou espere o redeploy automático acontecer).

## Parte 5 — Testar

1. Espere o status do serviço da API ficar verde ("Active").
2. Clique no link gerado na Parte 2 (algo como
   `https://brflor-hub-production.up.railway.app`).
3. Adicione `/docs` no final da URL — isso te leva para a documentação
   interativa (Swagger), onde você pode clicar e testar tudo (registrar
   usuário, fazer login, listar oportunidades) direto do navegador, exatamente
   como fizemos na demonstração.

## Observação importante

Essa primeira publicação sobe **a API e o banco de dados** — suficiente para
você navegar, testar e mostrar o sistema funcionando. O worker que roda a
coleta e a análise de IA **automaticamente em segundo plano** (Celery + Redis)
é um passo adicional, que fazemos depois que você validar que este primeiro
deploy está funcionando — para não multiplicar a complexidade de uma vez só.

Qualquer erro que aparecer no processo, tira um print e me manda que eu leio o
erro e te digo exatamente o que fazer.
