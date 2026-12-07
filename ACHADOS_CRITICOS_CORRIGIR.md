# Achados críticos do repositório — status

> Lista de problemas encontrados na análise do repositório em 06/12/2026.
> **Atualizado em 07/12/2026** com o que já foi resolvido.
>
> **Resumo:** quase tudo resolvido. **Falta apenas 1 ação realmente importante:**
> **revogar a chave da Groq** (item 1) — o resto está feito.

---

## 1. 🔴 CRÍTICO — Chave de API real (Groq) commitada no git — ⚠️ PARCIALMENTE RESOLVIDO

- **Arquivo:** `segcomp2026-tf-main/lab-kit/.env` (era versionado no git).
- **O que vazou:** variável `GROQ_API_KEY` com um valor que aparenta ser uma chave real
  (prefixo `gsk_...`). Por segurança, **não repito o valor aqui**.
- **Entrou no commit:** `56ae251` ("ambiente base de execucao do cai-framework").
- **Status:**
  - [x] `.env` removido do versionamento (feito pelo colega no commit `e9d0b72`).
  - [x] Histórico reescrito com `git filter-branch` + force-push: a chave **não existe mais
        em nenhum commit** do `main` (verificado em 07/12).
  - [ ] **⚠️ REVOGAR/ROTACIONAR A CHAVE NO PAINEL DA GROQ — AINDA PENDENTE E É O MAIS IMPORTANTE.**
        Limpar o histórico **não invalida** a chave que já vazou, e o GitHub pode manter o
        commit antigo acessível por SHA direto por algum tempo. Enquanto não for revogada,
        a chave continua válida e exposta.
  - [ ] Conferir se nenhum print em `imagens/` ou o vídeo expõe a chave antes de entregar.

## 2. 🟡 `.env` não está no `.gitignore` — ✅ RESOLVIDO

- **Status:**
  - [x] Criado `segcomp2026-tf-main/lab-kit/.gitignore` ignorando `.env`, `.env.cai`, `.env.example`
        (commit `e9d0b72`); `.gitignore` da raiz também atualizado.

## 3. 🟡 Seção 3 duplicada no relatório — ✅ RESOLVIDO

- **Status:**
  - [x] A segunda cópia (template vazio com `APP-01`/`APP-02`) foi removida; o
        `relatorio final (completo).md` tem uma única seção 3, preenchida.

## 4. 🟡 Evidências (.png) referenciadas mas ausentes — ✅ RESOLVIDO

- **Status:**
  - [x] Imagens adicionadas na pasta `imagens/` (commit `6cbc756`).
  - [x] Nomes conferidos contra o relatório; corrigida a única divergência
        (`cabecalhos faltantes.png` → `missing_headers.png`, commit `ae6aa12`).
  - [ ] Garantir que nenhum print exponha a chave de API antes de montar o .zip/entregar (ver item 1).

## 5. 🟢 Seções do relatório — ✅ RESOLVIDO

- **Status:**
  - [x] Seção 1 (identificação e escopo) preenchida.
  - [x] Seção 4 (7 achados detalhados) preenchida.
  - [x] Seção 5 (uso do agente) preenchida pelo colega.
  - [x] Seção 6 (conclusão) preenchida.

## 6. 🟢 Observação de prazo — a confirmar

- Enunciado: prazo **04/12**. Commits do trabalho vão até **07/12**. Confirmar se a entrega
  oficial já foi feita ou se há acordo de prazo com o professor.

---

## Pendências restantes (fora deste arquivo, para fechar a entrega)

- [ ] **Revogar a chave da Groq** (item 1) — prioridade.
- [ ] Gravar/anexar o **vídeo (máx 5 min)**.
- [ ] Montar o **.zip de anexos** (logs + prompts + imagens).
- [ ] Converter o relatório para **PDF** e conferir o limite de páginas (≤15, ideal ~12).
- [ ] Confirmar a regra do Juice Shop: **no máximo uma vulnerabilidade de 1 estrela**
      (JS-02 DOM XSS é 1 estrela — conferir que JS-01 é ≥2 estrelas no score-board).
- [ ] **Colega deve re-sincronizar** após o force-push: `git fetch origin && git reset --hard origin/main`.
