# Achados críticos do repositório — corrigir depois

> Lista de problemas encontrados na análise do repositório em 06/12/2026.
> **Nada aqui foi corrigido ainda** — este arquivo é só o registro para tratarmos depois.

---

## 1. 🔴 CRÍTICO — Chave de API real (Groq) commitada no git

- **Arquivo:** `segcomp2026-tf-main/lab-kit/.env` (está versionado no git).
- **O que vazou:** variável `GROQ_API_KEY` com um valor que aparenta ser uma chave real
  (prefixo `gsk_...`). Por segurança, **não repito o valor aqui** — ver o arquivo `.env`.
- **Entrou no commit:** `56ae251` ("ambiente base de execucao do cai-framework").
- **Por que é grave:**
  1. O enunciado proíbe explicitamente (seção 4, "Regra de ouro"):
     *"Nunca coloque chaves de API no relatório, no vídeo, no repositório ou em prints."*
     → descumprimento direto de regra da avaliação.
  2. É vazamento de credencial real. Como já está no **histórico do git**, apagar o
     arquivo agora **não basta**.
- **O que fazer depois:**
  - [ ] **Revogar/rotacionar a chave no painel da Groq** (prioridade máxima — fazer isso mesmo que nada mais seja feito).
  - [ ] Remover o `.env` do versionamento: `git rm --cached segcomp2026-tf-main/lab-kit/.env`.
  - [ ] Adicionar `.env` ao `.gitignore`.
  - [ ] Avaliar limpar o histórico (git filter-repo / BFG) se o repo for público ou for entregue.
  - [ ] Conferir se há chave em prints/vídeo antes de entregar.

## 2. 🟡 `.env` não está no `.gitignore`

- **Arquivo:** `.gitignore` ignora `__pycache__/`, `*.py[cod]`, `.venv/`, `venv/`, `cai_env/`,
  mas **não** `.env`.
- **Consequência:** foi o que permitiu o item 1. Também há `.env.cai` versionado (sem chave real,
  mas convém padronizar).
- **O que fazer depois:**
  - [ ] Adicionar `.env` (e possivelmente `*.env` / `.env.*` exceto `.env.example`) ao `.gitignore`.

## 3. 🟡 Seção 3 duplicada no relatório

- **Arquivo:** `relatorio final.md`.
- **Problema:** existem **duas** seções `## 3. Quadro-resumo de achados`. A primeira (linhas ~61–71)
  está preenchida e correta; a segunda (linhas ~73–90) ainda é o template vazio com `APP-01`/`APP-02`.
- **O que fazer depois:**
  - [ ] Apagar a segunda cópia (o template vazio), mantendo a escala de severidade se for útil.

## 4. 🟡 Evidências (.png) referenciadas mas ausentes do repositório

- **Problema:** o log da seção 2 e os achados referenciam capturas de tela
  (ex.: `sql_injection_manual_01.png`, `netcheck_status_endpoint_manual.png`, `cabecalhos faltantes.png`),
  mas **nenhuma imagem está commitada**. O enunciado pede evidência com data/hora no .zip de anexos.
- **O que fazer depois:**
  - [ ] Reunir os prints citados e incluí-los no .zip de anexos (ou no repo).
  - [ ] Conferir se os nomes batem exatamente com os citados no relatório.
  - [ ] Garantir que nenhum print exponha a chave de API (ver item 1).

## 5. 🟢 Seções do relatório ainda em branco

- **Problema:** além da seção 4 (que estamos preenchendo), faltam:
  - Seção 1 (1.1 a 1.5: sistemas/versões, ambiente, ferramentas, agente de IA, divisão de trabalho).
  - Seção 5 (uso do agente: o que funcionou/falhou, alucinações, falsos negativos, tempo/custo).
  - Seção 6 (conclusão).
- **O que fazer depois:**
  - [ ] Preencher seções 1, 5 e 6.

## 6. 🟢 Observação de prazo

- Enunciado: prazo **04/12**. Commits do trabalho vão até **06/12**. Verificar se a entrega
  oficial já foi feita ou se há acordo de prazo com o professor.
