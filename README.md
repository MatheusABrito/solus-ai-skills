# 🚀 Solus AI Skills — Google Antigravity

Conjunto corporativo de **Skills**, **Automações** e **Padrões de Engenharia** para o **Google Antigravity**, customizado para o ecossistema do **ERP Solus Saúde** (Delphi, Oracle, PHP/SolusWeb, React/TypeScript e Java).

---

## ⚡ Instalação Rápida (1 Clique)

Para instalar ou atualizar todas as skills na sua máquina local:

1. Clone este repositório no seu computador:
   ```bash
   git clone <URL_DO_SEU_REPOSITORIO> solus-ai-skills
   cd solus-ai-skills
   ```

2. Execute o script de instalação no PowerShell:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\install.ps1
   ```

Pronto! Os arquivos serão copiados automaticamente para a pasta global de configurações do Antigravity (`%USERPROFILE%\.gemini\config\skills`). O Antigravity já reconhecerá todas as skills imediatamente.

---

## 📦 Catálogo de Skills Incluídas

### 🔍 1. Diagnóstico e Análise de Demandas
| Skill | Descrição |
|---|---|
| **`analise-correcoes`** | Investiga chamados de correção e bugs (Delphi, Oracle, PHP, React), gera plano de implementação em 3 camadas e sincroniza o card Kanban no Obsidian. |
| **`analise-demanda-solus`** | Analisa chamados brutos ou laudos funcionais, investiga a causa raiz comprovada no código em 6 superfícies e gera artefato de análise com roteiro técnico completo para o desenvolvedor. |
| **`analise-delphi-solus`** | Analisa units, classes, métodos e formulários Delphi/VCL, mapeando dependências, acoplamento e regras de negócio. |
| **`analise-db-solus`** | Analisa packages, procedures, triggers, views e tabelas Oracle, orientando a criação de scripts de migração estrutural (`campos/`). |
| **`analise-php-solus`** | Analisa controllers, models e views do portal SolusWeb (legado procedural e MVC `solusweb_5_0`). |
| **`analise-react-solus`** | Analisa componentes React, hooks, stores Redux Toolkit e serviços da API no portal `web_beneficiario`. |

### 🛡️ 2. Revisão de Código (Pré-Commit / PR)
| Skill | Descrição |
|---|---|
| **`review-delphi-solus`** | Checklist de segurança e qualidade para Delphi: SQL injection, ANSI JOIN proibido, gestão de memória (`try..finally`), encoding UTF-8 com BOM + CRLF e LGPD. |
| **`review-db-solus`** | Checklist para PL/SQL Oracle: DDL restrito via `PKG_DDL`, limites de 30 chars, SQL dinâmico sem bind, `SELECT INTO` e encoding. |
| **`review-php-solus`** | Auditoria de segurança em SolusWeb: SQL injection com `addParam`, IDOR, CSRF, sessão e separação de camadas. |
| **`review-react-solus`** | Auditoria frontend: regras de negócio na camada correta, prevenção de re-renders desnecessários e PII em logs. |

### 🌿 3. Padrão Corporativo Git & Pull Requests
| Skill | Descrição |
|---|---|
| **`git-solus`** | Garante 100% de conformidade com o Git corporativo da Solus:<br>• **Branches:** Apenas `hotfix/(chamado)descricao` ou `feature/(chamado)descricao`.<br>• **Commits:** Conventional Commits **SEM escopo** (ex: `fix: ...`, `feat: ...`), minúsculas, até 72 chars e sem ponto final.<br>• **Pull Requests:** Abertura obrigatória em modo `--draft` com o template oficial. |
| **`abrir-pr`** | Prepara, valida e abre Pull Requests no GitHub via GitHub CLI (`gh pr create --draft`), executando checagem prévia de build (`yarn build`), garantindo título idêntico ao nome da branch e anexando links de Análise e Evidências. |

### 📋 4. Sincronização, Testes & Criação de Skills
| Skill | Descrição |
|---|---|
| **`notion-solus`** | Publica análises de chamados e evidências de testes diretamente em uma base de dados no Notion com blocos nativos (tabelas, códigos coloridos, callouts e tags). |
| **`teste-integracao`** | Auxilia na criação, revisão e execução de testes de integração Java Maven do módulo Comercial. |
| **`skill-creator`** | Conduz entrevista de alinhamento, projeta estrutura modular, redige `SKILL.md` com diretivas de alta aderência para LLMs e aplica checklists de validação para criação de novas skills. |
| **`build-delphi-solus`** | Executa `yarn build` de APIs Delphi com tratamento preventivo de falhas de encoding no `wide_linux.py`, preservando 100% das alterações locais para teste de versão beta. |

---

## ⚙️ Configurando a Sincronização com o Notion (Opcional)

Se você deseja registrar automaticamente os artefatos de análise no seu Notion pessoal ou da equipe:

1. Acesse [notion.so/profile/integrations](https://www.notion.so/profile/integrations) e crie uma nova integração interna.
2. Copie o **Internal Integration Secret** (`ntn_...`).
3. Crie uma página ou tabela no Notion (ex: *"Chamados & Análises Solus"*) e conecte a integração (clique em `...` no topo da página > **Conexões** > selecionar sua integração).
4. Abra o arquivo `%USERPROFILE%\.gemini\config\notion_config.json` e insira seu token e o ID da base:
   ```json
   {
     "token": "ntn_SEU_TOKEN_AQUI",
     "database_id": "ID_DO_SEU_DATABASE"
   }
   ```
5. Pronto! Sempre que terminar uma análise no Antigravity, basta dizer: *"manda essa análise pro Notion"*.

---

## 🔒 Segurança e Boas Práticas

* **Nenhuma credencial ou token privado** é comitado neste repositório.
* Arquivos como `notion_config.json` estão protegidos no `.gitignore`.
* Ao contribuir com novas skills, garanta que caminhos usem variáveis de ambiente (como `%USERPROFILE%`) para manter a portabilidade entre desenvolvedores.
