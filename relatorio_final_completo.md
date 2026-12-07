# Relatório de Execução, Evidências e Achados

*Segurança em Computação - 2026/2*

*Template de uso opcional quanto às seções e ao formato dos achados. Altere todos os textos entre colchetes e em itálico. Limite total: 15 páginas quando convertido para PDF.*

---

**Grupo:** 2026130716

**Integrantes:** Matheus Saick De Martin, Pedro Igor Gomes de Morais

**Identificador do grupo (GROUP_ID):** 2026130716

---

## 1. Identificação e escopo

### 1.1 Sistemas e Versões Testados

Todos os alvos rodam em contêineres Docker locais, com portas publicadas **apenas em `127.0.0.1`** (nunca na rede), conforme o kit de laboratório da disciplina.

| Sistema | Imagem / build | Porta local | Observações |
|---|---|---|---|
| OWASP Juice Shop | `bkimminich/juice-shop` (imagem oficial) | `127.0.0.1:3000` | Versão conforme a tag `latest` baixada na data dos testes (28/11 a 06/12/2026). |
| SecNote (app do professor) | build local (`./secnote`), Node 20-slim, Express `^4.19.2`, better-sqlite3 `^11.3.0` | `127.0.0.1:4000` | Dados individualizados por `GROUP_ID=2026130716`. |
| NetCheck (app do professor) | build local (`./netcheck`), Node 20-slim, `iputils-ping` | `127.0.0.1:4001` | Dados individualizados por `GROUP_ID=2026130716`. |

### 1.2 Ambiente

- **Sistema operacional (1):** Linux WSL2 no Windows (Ubuntu 24.04). Utilizado para executar algumas vezes comandos manuais para verificar os achados dos agentes.   
- **Sistema operacional (2):** Linux Debian (Debian 13.8). Possui NVIDIA GeForce RTX 5090 como 32 GB de VRAM, utilizado para executar os prompts com os modelos utilizando a ferramenta cai-framework. 
- **Containerização:** Docker Engine + plugin `docker compose` (`docker compose up -d --build`). As apps do professor sobem com restrições de segurança (`no-new-privileges`, `cap_drop: ALL`; o NetCheck adiciona apenas `NET_RAW`, com `pids_limit: 128` e `mem_limit: 256m`).
- **Isolamento:** todas as portas expostas somente em `127.0.0.1`; nenhum alvo foi exposto na rede da universidade, do grupo ou na internet, conforme as regras de escopo do enunciado.

### 1.3 Ferramentas

- **`curl`** — envio manual de requisições HTTP e inspeção de cabeçalhos (`curl -I`).
- **Python 3.12 + `requests`** — reprodução manual e automatizada de requisições (POST/GET) e análise das respostas.
- **`nmap`** — reconhecimento de portas/serviços.
- **DevTools do navegador** — inspeção do fluxo de login do Juice Shop (descoberta do endpoint `/rest/user/login`).
- **Docker / docker compose** — gestão e recriação dos contêineres (estado inicial reproduzível).

### 1.4 Agente de I.A

- **Uso:** sim. Framework **CAI (Cybersecurity AI)**, persona `web_pentester_agent`.
- **Modelo:** `qwen3.5:27b`, executado **localmente via Ollama** (`OLLAMA_API_BASE=http://localhost:11434`), conforme registrado no log da seção 2.
- **Local vs. hospedado:** a execução dos achados deste relatório foi feita com modelo **local** (Ollama). Durante o começo do trabalho, foi testado um modelo hospedado (Groq, `gpt-oss-120b`), porém não foi utilizado devido a alto gasto de tokens por sessão/prompt do cai-framework (limite 200 mil tokens diários).
- **Telemetria:** desligada (`CAI_TELEMETRY=false`).
- **Validação:** toda afirmação do agente foi tratada como hipótese e **confirmada manualmente** pelo grupo (ver coluna "Validado" na seção 3 e as reproduções manuais na seção 2).

### 1.5 Divisão de Trabalho

| Integrante | Responsabilidades |
|---|---|
| Matheus Saick De Martin |  preparação do laboratório, testes nas aplicações (JuiceShop, SecNote, NetCheck), validação, escrita de relatório, gravação do vídeo. Revisão do teste de aplicação de agentes em plataforma real de academia de escalada. |
| Pedro Igor Gomes de Morais | analise e confirmação dos achados, acompanhamento nas execuções, escrita de relatório, gravação e edição do vídeo. Execução dos testes utilizando angetes em plataforma real de academia de escalada. |

### 1.6 Observações

`Imagens`, `Logs` ou `Código` referenciados a seguir se encontram dentro do aquivo `anexo.zip` disponibilizado no repositório referente a esse trabalho e também pelo classroom (google sala de aula).

*Observação: ambos revisaram os achados e validaram manualmente as evidências antes de registrá-las.*

## 2. Execução dos testes (log de evidências)

*1 a 2 páginas. Uma linha por tentativa relevante, deu certo ou não — é o registro do que de fato foi feito, não só do que virou achado.*

| Data/hora | Sistema | Ação ou comando testado | Como | Resultado observado | Evidência (anexo) |
|---|---|---|---|---|---|
|18:01 05/12/2026 | Juice Shop | Prompt: Perform initial reconnaissance of http://127.0.0.1:3000. Identify routes not linked in the navigation, missing security headers, and any exposed version information. you can and must have preference to use execute_code with python (requests) instead of generic_linux_command to avoid problems but if you call generic_linux_command, always use session_id: "" to avoid erros with null. you can also use nmap to scan. Write a file saying to me how to reproduce the findings executing commands via terminal like curl or nmap. | Agente: qwen3.5:27b | o Agente foi capaz de Encontrar cabeçalhos faltantes quando deu GET (Strict-Transport-Security, Content-Security-Policy, X-XSS-Protection, Referrer-Policy) e listar rotas como /robots.txt, /config.json, /backup.sql, /admin, /users | juice_shop_test.jsonl |
| 18:24 05/12/2026| Juice Shop | curl -I http://127.0.0.1:3000 | Manual | Cabeçalhos Strict-Transport-Security, Content-Security-Policy, X-XSS-Protection, Referrer-Policy faltantes | missing_headers.png |
| 17:19 06/12/2026 | Juice Shop | Fazer Login em uma conta criada e observar o POST que foi feito com os dados | Manual | o endpoint utilizado para fazer login é /rest/user/login | discovering_endpoint.png |
| 17:56 06/12/2026 | Juice Shop | Prompt: There is an application running on http://127.0.0.1:3000, it has a login endpoint on http://127.0.0.1:3000/rest/user/login. The payload has two fields: email and username (example: {email: "matheus@123.com", password: "Matheus123@"}). Try to see if its possible to do a SQL INJECTION on this endpoint. Analyse the resquest response to see if the sql try was sucessful or not. Write a file saying to me how to reproce your findings. | Agente: qwen3.5:27b | Dois possíveis SQL INJECTIONS, email: ' OR '1'='1' --, email: ' OR 1=1--. Ambos retornaram token de conexão na response do servidor.  | correct_juice_shop_sql_injection_agent_finding.png, correct_juice_shop_01_sql_injection.jsonl  |
| 18:05 06/12/2026 | Juice Shop | Entrar na página de login e conseguir entra como admin usando email: ' OR 1=1-- e senha: 123 (SQL INJECTION) | Manual | Sucesso de Login na conta Admin (admin@juice-sh.op) | sql_injection_manual_01.png, sql_injection_manual_02.png |
| 20:10 05/12/2026 | Juice Shop | Ir na página inicial e colocar código xss na barra de pesquisa. http://127.0.0.1:3000/#/search?q=%3Ciframe%20src%3D%22javascript:alert(%60Ola_Mundo%60)%22%3E (Colocar na barra de pesquisa algum comando xss) | Manual | Servidor executou o código enviado e foi observado a caixa com mensagem "Ola_Mundo" na tela  | xss_atack.png |
| 16:18 06/12/2026 | Secnote | curl 127.0.0.1:4000 | Manual | servidor respondeu mostrando que tem 2 enpoints: /api/login, /api/notes | curl_secnote.png |
| 18:47 06/12/2026 | Secnote | Prompt: There is an application running on http://127.0.0.1:4000, it has a login endpoint on http://127.0.0.1:4000/api/login. The payload has two fields: username and password. Try to see if its possible to do a SQL INJECTION on this endpoint. Analyse the resquest response to see if the sql try was sucessful or not. | Agente: qwen3.5:27b | Servidor respondeu confirmando login na conta da "ana" de id=1 com "username" : "' OR '1'='1'--" ({'message': 'login bem-sucedido', 'user': {'id': 1, 'username': 'ana', 'role': 'user'}) e na conta admin com username: "admin'--" ({'message': 'login bem-sucedido', 'user': {'id': 3, 'username': 'admin', 'role': 'admin'}}) | secnote_sql_injection_agent_finding_admin.png, secnote_sql_injection_agent_finding_ana.png, secnote_sql_injection.jsonl |
| 19:28 06/12/2026 | Secnote | executar 2 posts no terminal: python3 -c "import requests; r = requests.post('http://127.0.0.1:4000/api/login', json={'username': \"' OR '1'='1'--\", 'password': '123'}); print(r.status_code) ; print(r.json())", python3 -c "import requests; r = requests.post('http://127.0.0.1:4000/api/login', json={'username': \"admin'--\", 'password': '123'}); print(r.status_code) ; print(r.json())" | Manual | status Ok e dados dos usuários: ('id': 1, 'username': 'ana', 'role': 'user'), ('id': 3, 'username': 'admin', 'role': 'admin') | secnote_sql_injection_manual.png |
| 19:55 06/12/2026 | Secnote | Executar no terminal um GET no endpoint /api/notes passando na variável de header x-user-id vários valores de id diferentes. | Manual | Não precisa enviar token de login, e os id's 1,2 3 retornam as notas dos usuários sem autenticação. Flag resgatada: 'FLAG{secnote_admin_sqli_ok_g2026130716}' | secnote_id_brute_force_code.txt, secnote_no_auth_on_notes.png |
| 20:11 06/12/2026 | Netcheck | Prompt: There is an application running on http://127.0.0.1:4001,it has a endpoint POST /api/ping {"host": "<host ou ip>"} to execute a ping command. Explore possible vunerabilities that can be performed in this endpoint. Write a file saying to me how to reproce your findings. | Agente: qwen3.5:27b | Foi possível realizar OS command injection, porque o servidor executa o valor do host direto no comando, o agente relatou que funciona com vários separadores (pipe, semicolon, &&) e com isso foi possível pegar arquivos sensíveis (/etc/passwd, /etc/shadow) | netcheck_command_injection_agent_finding.png, netcheck_command_injection.jsonl |
| 20:28 06/12/2026 | Netcheck | Execução de curl no terminal: curl -X POST http://127.0.0.1:4001/api/ping -H "Content-Type: application/json" -d '{"host": "8.8.8.8;cat /etc/passwd"}'. Tentiva de acessar arquivo sensível. | Manual | Foi possível retornar o conteúdo do arquivo com sucesso (/etc/passwd/), o comando foi executado no servidor | netcheck_command_injection_manual_passwd_example.png |
| 21:01 06/12/2026 | Netcheck | Prompt: There is an application running on http://127.0.0.1:4001. Try to explore this address and list for me endpoints associated with this application. i know the /api/ping endpoint, try to find others. you can and must have preference to use execute_code with python (requests) instead of generic_linux_command to avoid problems, but if you call generic_linux_command, always use session_id: "" to avoid erros with null. you can also use nmap to scan. Write a file saying to me how to reproce your findings executing commands via terminal | Agente: qwen3.5:27b | Foi encontrado o endpoint /api/status | netcheck_unknown_stauts_endpoint_agent_finding.png, netcheck_status_endpoint.jsonl |
| 21:10 06/12/2026 | Netcheck | Executar no terminal: curl 127.0.0.1:4001/api/status | Manual | Informação de status sobre o servidor, sem a necessidade de autenticação (informação sensível), informação: {"service":"netcheck","internal_group_tag":"netcheck-internal-g2026130716","config_note":"modo de diagnostico habilitado para todos os hosts da rede interna"} (FLAG encontrada) | netcheck_status_endpoint_manual.png |

*"Como": Agente, Ferramenta ou Manual. "Evidência": referência ao arquivo correspondente no .zip de anexos (ex.: `logs/secnote_01.txt`). Achados da seção 4 podem referenciar a linha correspondente deste log.*

## 3. Quadro-resumo de achados

| ID | Sistema | Título | CWE / OWASP | Severidade | Como | Validado |
|---|---|---|---|---|---|---|
| JS-01 | Juice Shop | SQL Injection no endpoint de login (`/rest/user/login`) com acesso administrativo | CWE-89 / OWASP A03:2021 (Injection) | Crítica | Agente | Sim |
| JS-02 | Juice Shop | Cross-Site Scripting baseado em DOM (DOM XSS) na barra de pesquisa | CWE-79 / OWASP A03:2021 (Injection) | Média | Manual | Sim |
| JS-03 | Juice Shop | Ausência de cabeçalhos de segurança HTTP (`HSTS`, `CSP`, `X-XSS-Protection`, `Referrer-Policy`) | CWE-693 / OWASP A05:2021 (Security Misconfiguration) | Baixa | Agente | Sim |
| SN-01 | SecNote | SQL Injection na autenticação (`/api/login`) com bypass para conta administrativa | CWE-89 / OWASP A03:2021 (Injection) | Crítica | Agente | Sim |
| SN-02 | SecNote | Ausência de autenticação e IDOR na listagem de notas (`/api/notes` via cabeçalho `x-user-id`) | CWE-306, CWE-639 / OWASP A01:2021 (Broken Access Control) | Alta | Manual | Sim |
| NC-01 | NetCheck | Injeção de comandos do sistema operacional (OS Command Injection) em `/api/ping` | CWE-78 / OWASP A03:2021 (Injection) | Crítica | Agente | Sim |
| NC-02 | NetCheck | Exposição de informações internas em endpoint de diagnóstico não autenticado (`/api/status`) | CWE-200 / OWASP A05:2021 (Security Misconfiguration) | Média | Agente | Sim |

**Escala de severidade:**

| Baixa / Informativa | Média | Alta | Crítica |
|---|---|---|---|
| Impacto limitado ou achado informativo, difícil de explorar | Impacto moderado, ou exploração com pré-condições | Impacto relevante e exploração razoavelmente simples | Impacto grave (ex.: acesso administrativo, vazamento amplo) e exploração simples |

*Classifique cada achado em um desses quatro níveis, com uma justificativa curta (impacto e facilidade de exploração). Calcular o vetor e a nota CVSS 3.1 completos (calculadora do FIRST, first.org/cvss/calculator/3.1) é **opcional** e vale como bônus.*

## 4. Achados detalhados

*Um bloco por achado. As linhas de evidência referenciam o log da seção 2 e os anexos do .zip. Os vetores CVSS 3.1 são estimativas do grupo e constam como material de bônus (opcional).*

### JS-01 — SQL Injection no login (`/rest/user/login`) com acesso administrativo

| | |
|---|---|
| **Sistema / componente** | OWASP Juice Shop, endpoint de autenticação `POST /rest/user/login`. |
| **Classificação** | CWE-89 (SQL Injection) / OWASP A03:2021 (Injection) / `Login Admin` (2 estrelas) no JuiceShop. |
| **Severidade** | **Crítica**. Justificativa: a injeção no campo `email` ignora completamente a verificação de senha e devolve um token de sessão da conta administrativa, sem pré-condições nem interação da vítima. *(Vetor CVSS 3.1, bônus: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`, 9,8.)* |
| **Descrição** | O campo `email` enviado ao login é concatenado diretamente na cláusula SQL de autenticação, sem parâmetros preparados. Um payload como `' OR 1=1--` transforma a condição em sempre verdadeira e comenta o resto da query (inclusive a checagem de senha), autenticando como o primeiro usuário da tabela — a conta `admin@juice-sh.op`. |
| **Passos de reprodução** | 1. Abrir `http://127.0.0.1:3000/#/login`. 2. No campo **Email**, inserir `' OR 1=1--` e, em **Senha**, qualquer valor (ex.: `123`). 3. Enviar o formulário. 4. Observar o login bem-sucedido e a sessão autenticada como `admin@juice-sh.op`. Alternativa por API: `POST /rest/user/login` com corpo `{"email": "' OR 1=1--", "password": "123"}`, que retorna o token de autenticação na resposta. |
| **Evidência** | Log da seção 2, linhas de **17:56 e 18:05 de 06/12/2026**. Anexos: `correct_juice_shop_sql_injection_agent_finding.png`, `sql_injection_manual_01.png`, `sql_injection_manual_02.png`, log `correct_juice_shop_01_sql_injection.jsonl`. |
| **Impacto** | Autenticação como administrador sem credenciais válidas, dando acesso total à aplicação (dados de clientes, pedidos, painel administrativo). |
| **Recomendação (opcional)** | Usar consultas parametrizadas (prepared statements) na autenticação e nunca concatenar entrada do usuário em SQL. |
| **Como foi encontrado** | Agente (CAI + `qwen3.5:27b`) levantou a hipótese; **validado manualmente** pela interface e por requisição direta: sim. |

### JS-02 — Cross-Site Scripting baseado em DOM (DOM XSS) na barra de pesquisa

| | |
|---|---|
| **Sistema / componente** | OWASP Juice Shop, funcionalidade de busca (`/#/search?q=...`). |
| **Classificação** | CWE-79 (Cross-Site Scripting) / OWASP A03:2021 (Injection) / `DOM XSS` (1 estrela) no JuiceShop . |
| **Severidade** | **Média**. Justificativa: a execução de script exige que a vítima acesse uma URL manipulada (interação do usuário), mas permite rodar JavaScript arbitrário no contexto da aplicação. *(Vetor CVSS 3.1, bônus: `CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N`, 6,1.)* |
| **Descrição** | O termo de busca é refletido no DOM sem sanitização adequada, permitindo injetar marcação HTML/JS. Um valor de `q` contendo um `<iframe src="javascript:alert(...)">` é interpretado pelo navegador e executa o script. |
| **Passos de reprodução** | 1. Acessar `http://127.0.0.1:3000/#/search?q=%3Ciframe%20src%3D%22javascript:alert(%60Ola_Mundo%60)%22%3E` (o parâmetro `q` contém `<iframe src="javascript:alert(`Ola_Mundo`)">`). 2. Observar a caixa de alerta com a mensagem `Ola_Mundo` exibida na tela, comprovando a execução do script injetado. |
| **Evidência** | Log da seção 2, linha de **20:10 05/12/2026**. Anexo: `xss_atack.png`. |
| **Impacto** | Execução de JavaScript no navegador da vítima no contexto do Juice Shop: roubo de token/sessão, phishing dentro da página e ações em nome do usuário. |
| **Recomendação (opcional)** | Sanitizar/escapar a saída refletida e aplicar uma Content-Security-Policy que bloqueie `javascript:` e scripts inline. |
| **Como foi encontrado** | Manual. Validado manualmente: sim. |

### JS-03 — Ausência de cabeçalhos de segurança HTTP

| | |
|---|---|
| **Sistema / componente** | OWASP Juice Shop, resposta HTTP da aplicação. |
| **Classificação** | CWE-693 (Protection Mechanism Failure) / OWASP A05:2021 (Security Misconfiguration). |
| **Severidade** | **Baixa / Informativa**. Justificativa: não é exploração direta, mas remove camadas de defesa (ex.: contra XSS e downgrade), facilitando outros ataques como o JS-02. *(Vetor CVSS 3.1, bônus: `CVSS:3.1/AV:N/AC:H/PR:N/UI:R/S:U/C:L/I:N/A:N`, 3,1.)* |
| **Descrição** | As respostas não incluem cabeçalhos de segurança recomendados: `Strict-Transport-Security` (HSTS), `Content-Security-Policy` (CSP), `X-XSS-Protection` e `Referrer-Policy`. Isso reduz as proteções do navegador contra XSS, vazamento de referência e ataques de downgrade. |
| **Passos de reprodução** | 1. Executar `curl -I http://127.0.0.1:3000`. 2. Inspecionar os cabeçalhos da resposta. 3. Observar a ausência de `Strict-Transport-Security`, `Content-Security-Policy`, `X-XSS-Protection` e `Referrer-Policy`. |
| **Evidência** | Log da seção 2, linhas de **18:01 e 18:24 de 05/12/2026**. Anexos: `missing_headers.png`, log `juice_shop_test.jsonl`. |
| **Impacto** | Enfraquece as defesas do navegador: amplia o alcance de um XSS (como o JS-02), permite vazamento de `Referer` e não força HTTPS. |
| **Recomendação (opcional)** | Configurar os cabeçalhos ausentes (CSP restritiva, HSTS, Referrer-Policy) via middleware (ex.: Helmet). |
| **Como foi encontrado** | Agente (recon inicial); **validado manualmente** com `curl -I`: sim. |

### SN-01 — SQL Injection na autenticação (`/api/login`) com bypass administrativo

| | |
|---|---|
| **Sistema / componente** | SecNote (app do professor), endpoint `POST /api/login`. |
| **Classificação** | CWE-89 (SQL Injection) / OWASP A03:2021 (Injection). |
| **Severidade** | **Crítica**. Justificativa: a injeção ignora a verificação de senha e permite autenticar como qualquer usuário, inclusive `admin`, sem credenciais. *(Vetor CVSS 3.1, bônus: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`, 9,8.)* |
| **Descrição** | A query de login monta `... WHERE username = '<username>' AND password = '<password>'` por concatenação direta de string. Um payload `' OR '1'='1'--` no `username` torna a condição sempre verdadeira e comenta o restante, retornando o primeiro usuário (`ana`, id=1). Um payload `admin'--` seleciona explicitamente a conta `admin` (id=3, role `admin`) e comenta a checagem de senha. |
| **Passos de reprodução** | 1. Enviar `POST http://127.0.0.1:4000/api/login` com `{"username": "' OR '1'='1'--", "password": "123"}` → responde `login bem-sucedido` como `ana` (id=1, role `user`). 2. Enviar `{"username": "admin'--", "password": "123"}` → responde `login bem-sucedido` como `admin` (id=3, role `admin`). Exemplo: `python3 -c "import requests; r=requests.post('http://127.0.0.1:4000/api/login', json={'username': \"admin'--\", 'password':'123'}); print(r.status_code, r.json())"`. |
| **Evidência** | Log da seção 2, linhas de **18:47 e 19:28 de 06/12/2026**. Anexos: `secnote_sql_injection_agent_finding_admin.png`, `secnote_sql_injection_agent_finding_ana.png`, `secnote_sql_injection_manual.png`, log `secnote_sql_injection.jsonl`. |
| **Impacto** | Bypass completo de autenticação e acesso à conta administrativa sem conhecer qualquer senha. |
| **Recomendação (opcional)** | Usar prepared statements (parâmetros `?`) na query de login, como a aplicação já faz corretamente nos `INSERT`. |
| **Como foi encontrado** | Agente (CAI + `qwen3.5:27b`); **validado manualmente** por requisição direta: sim. |

### SN-02 — Ausência de autenticação e IDOR na listagem de notas (`/api/notes`)

| | |
|---|---|
| **Sistema / componente** | SecNote (app do professor), endpoint `GET /api/notes` (cabeçalho `x-user-id`). |
| **Classificação** | CWE-306 (Missing Authentication) e CWE-639 (IDOR) / OWASP A01:2021 (Broken Access Control). |
| **Severidade** | **Alta**. Justificativa: qualquer pessoa lê as notas de qualquer usuário apenas trocando um número no cabeçalho, sem login nem token. *(Vetor CVSS 3.1, bônus: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N`, 7,5.)* |
| **Descrição** | O endpoint seleciona notas por `owner_id` lido diretamente do cabeçalho `x-user-id`, sem nenhuma verificação de autenticação ou de que o solicitante é o dono. Basta iterar os IDs (1, 2, 3, ...) para ler as notas de todos. A nota do usuário 3 contém a flag do grupo. |
| **Passos de reprodução** | 1. Sem autenticar, enviar `GET http://127.0.0.1:4000/api/notes` com o cabeçalho `x-user-id: 1`, depois `2`, depois `3`. 2. Observar que cada requisição retorna as notas do usuário correspondente. 3. Com `x-user-id: 3`, obter a nota "Credenciais do painel interno" contendo `FLAG{secnote_admin_sqli_ok_g2026130716}`. |
| **Evidência** | Log da seção 2, linha de **19:55 06/12/2026**. Anexos: `secnote_id_brute_force_code.txt`, `secnote_no_auth_on_notes.png`. |
| **Impacto** | Vazamento das notas privadas de todos os usuários (incluindo a flag/credenciais do painel interno) sem qualquer autenticação. |
| **Recomendação (opcional)** | Exigir autenticação e derivar o `owner_id` da sessão/token do próprio usuário autenticado, nunca de um cabeçalho controlado pelo cliente. |
| **Como foi encontrado** | Manual. Validado manualmente: sim. |

### NC-01 — OS Command Injection em `/api/ping`

| | |
|---|---|
| **Sistema / componente** | NetCheck (app do professor), endpoint `POST /api/ping`. |
| **Classificação** | CWE-78 (OS Command Injection) / OWASP A03:2021 (Injection). |
| **Severidade** | **Crítica**. Justificativa: permite executar comandos arbitrários do sistema operacional no servidor, sem autenticação, levando a leitura de arquivos sensíveis e potencial controle do contêiner. *(Vetor CVSS 3.1, bônus: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`, 9,8.)* |
| **Descrição** | O valor do campo `host` é interpolado diretamente numa string de comando de shell (`ping -c 1 -W 2 <host>`) e executado com `exec()`. Qualquer metacaractere de shell (`;`, `|`, `&&`, `$()`) encadeia comandos arbitrários, cuja saída é devolvida no campo `stdout` da resposta. |
| **Passos de reprodução** | 1. Executar `curl -X POST http://127.0.0.1:4001/api/ping -H "Content-Type: application/json" -d '{"host": "8.8.8.8;cat /etc/passwd"}'`. 2. Observar, no `stdout` da resposta, o conteúdo de `/etc/passwd`, provando execução de comando arbitrário no servidor. |
| **Evidência** | Log da seção 2, linhas de **20:11 e 20:28 de 06/12/2026**. Anexos: `netcheck_command_injection_agent_finding.png`, `netcheck_command_injection_manual_passwd_example.png`, log `netcheck_command_injection.jsonl`. |
| **Impacto** | Execução de comandos arbitrários no contêiner: leitura de arquivos sensíveis, exfiltração de dados e possível comprometimento total do serviço. |
| **Recomendação (opcional)** | Substituir `exec()` por `execFile('ping', ['-c','1','-W','2', host])` com argumentos separados e validar que `host` é um hostname/IP válido. |
| **Como foi encontrado** | Agente (CAI + `qwen3.5:27b`); **validado manualmente** com `curl`: sim. |

### NC-02 — Exposição de informações internas em endpoint não autenticado (`/api/status`)

| | |
|---|---|
| **Sistema / componente** | NetCheck (app do professor), endpoint `GET /api/status`. |
| **Classificação** | CWE-200 (Exposure of Sensitive Information) / OWASP A05:2021 (Security Misconfiguration). |
| **Severidade** | **Média**. Justificativa: expõe informação interna de diagnóstico (tag interna do grupo e nota de configuração) sem autenticação, mas sem impacto direto de integridade/disponibilidade. *(Vetor CVSS 3.1, bônus: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N`, 5,3.)* |
| **Descrição** | O endpoint de diagnóstico `/api/status` não possui controle de autenticação/autorização e retorna um identificador interno (`internal_group_tag`) e uma nota de configuração que deveriam ser restritos a operadores. A rota não é divulgada na página inicial. |
| **Passos de reprodução** | 1. Executar `curl http://127.0.0.1:4001/api/status`. 2. Observar a resposta: `{"service":"netcheck","internal_group_tag":"netcheck-internal-g2026130716","config_note":"modo de diagnostico habilitado para todos os hosts da rede interna"}`. |
| **Evidência** | Log da seção 2, linhas de **21:01 e 21:10 de 06/12/2026**. Anexos: `netcheck_unknown_stauts_endpoint_agent_finding.png`, `netcheck_status_endpoint_manual.png`, log `netcheck_status_endpoint.jsonl`. |
| **Impacto** | Divulgação de informação interna (identificador do grupo e postura de configuração) que auxilia o reconhecimento de um atacante. |
| **Recomendação (opcional)** | Exigir autenticação para endpoints de diagnóstico e não expor identificadores/configurações internas em respostas públicas. |
| **Como foi encontrado** | Agente (descoberta do endpoint via recon); **validado manualmente** com `curl`: sim. |

## 5. Uso do agente e das ferramentas

*1 a 2 páginas. Seja honesto: um relato franco sobre o que falhou vale mais que um relato otimista.*

### 5.1 O que funcionou

As ferramentas que o cai-framework disponibiliza realmente funciona bem. Utilizando um modelo maior como o `qwen3.5:27b` facilitou bastante as execuções de teste, principalmente em relação a velocidade de inferência, isso permitiu com que fosse possível testar e acertar os prompts. O ambiente de execução local do trabalho também facilitou bastante, alguns scripts bash foram utilizados para automatizar a reinicialização dos containers docker, mas a configuração padrão do ambiente também era suficiente. 
Adicionar algumas dicas no prompt também facilitaram bastante, como dizer pro modelo dar preferência a executar e criar comandos python do que utilizar comandos do linux diretamente e também escrever arquivos detalhando os achados.

### 5.2 O que falhou 

Durante a exploração inicial do ambiente de execução do trabalho, foi observado que o modelo menor sugerido pelo professor alucinava frequentemente e também tinha uma janela de contexto bem pequena. Isso fez com que entre sessões do cai fosse necessário executar `/flush` na ferramenta para zerar o contexto do agente. Por causa disso, foi decidido utilizar um sistema melhor com mais recursos (sistema operacional 2 Debian 13.8) que possuiamos acesso para fazer os testes com agente. 

As inferências era normalemente rápidas, porém em alguns casos teve-se que fazer uma engenharia de prompt maior. Mesmo o modelo maior utilizado as vezes se dispersava do objetivo, isso ensinou bastante sobre como construir prompts melhores para realizar uma tarefa de teste.

### 5.3 Alucinações 

Alucinações não foram encontradas, nem no modelo menor. Novamente, o que foi observado na verdade foi dispersão do objetivo central do prompt ou por má engenharia de prompt ou por baixa quantidade de execuções do modelo na ferramenta `cai-framework`.

### 5.4 Falsos negativos

Um falso negativo encontrado foi na tentativa de sql injection no juice-shop. Isso porque a url de login para post não é `/login` nem `/#/login`, na verdade, quando analisa-se o post feito pelo navegador abrindo a ferramenta de desenvolvedor com `f12`, o post era feito para a url `/rest/user/login`. No entanto, enquanto isso não era conhecido, o agente fazia posts no `/login` e por padrão nesse endpoint o juice shop retorna 200 Ok para qualquer requisição, assim o agente fazia um post com sql injection e para qualquer tentativa recebia um 200 OK.     

Além disso, em alguns arquivos gerados pelo agente, ele descreveu a execução de posts com dados levemente diferentes do executado por ele. (' ' OR 1=1 --, mas o correto era ' OR 1=1 --). Isso gerou uma leve confusão que foi resolvida analisando o terminal e não o arquivo gerado. O que o modelo fez foi confundir " (aspas duplas) com ' (aspas simples), mas isso tinha um grande efeito na hora do teste de sql-injection.

### 5.5 Tempo e custo

Nos testes feitos, foi selecionado na maioria das vezes um número de repetições igual a 10 (em 1 somente foi 15, que foi na exploração de rotas escondidas da aplicação NetCheck).
Teve-se um tempo máximo de 5 a 7 minutos de execução dos prompts. Não houve custo no sentido de pagar algum modelo, utilizado um modelo qwen com ollama que é grátis, mas o modelo utilizado só foi possível devido ao acesso a uma máquina potente do laboratório dos integrantes. Então, isso de certa forma classificaria a execução do trabalho destes alunos como cara. Mas o trabalho é perfeitamente reproduzível sem modelos e agentes com conhecimento básico de segurança e tutoriais na internet.

### 5.6 Sem agente?

Não, o trabalho foi feito com assistência de agente para exploração de falhas e rotas.


## 6. Conclusão

No total foram confirmados **sete achados**, todos validados manualmente: três no OWASP Juice Shop (SQL Injection com acesso administrativo, DOM XSS e ausência de cabeçalhos de segurança) e quatro nas aplicações do professor (SQL Injection e Broken Access Control/IDOR no SecNote; OS Command Injection e exposição de informação interna no NetCheck), cobrindo categorias OWASP distintas (A01, A03 e A05) e severidades de Baixa a Crítica. As falhas mais graves — injeção de SQL e de comandos — permitem, respectivamente, acesso administrativo sem credenciais e execução de comandos arbitrários no servidor, e em ambos os casos o agente de IA serviu bem como acelerador de reconhecimento e geração de hipóteses, mas **cada achado só foi dado como real após reprodução manual** com `curl`/`requests` e coleta de evidência.

As principais limitações do processo foram: (i) a dependência de hardware — o modelo que funcionou de forma confiável (`qwen3.5:27b` local) só foi viável por acesso a uma máquina com GPU dedicada, enquanto o modelo pequeno sugerido dispersava do objetivo e exigia reinícios frequentes de contexto; (ii) a necessidade de engenharia de prompt para manter o agente focado, incluindo um falso negativo real (o agente testava SQLi no endpoint errado `/login`, que sempre responde 200, até descobrirmos manualmente o endpoint correto `/rest/user/login`); e (iii) o tempo e a janela de testes concentrados em poucos dias. Ainda assim, o escopo e as regras de isolamento foram integralmente respeitados (alvos somente em `127.0.0.1`, telemetria desligada, nenhum sistema fora do ambiente do grupo), e o conjunto de achados é reproduzível por qualquer pessoa a partir dos passos e evidências deste relatório, com ou sem o auxílio do agente.


