import os
import sys
import re
import argparse
from datetime import datetime

VAULT_DIR = os.path.join(os.path.expanduser("~"), "Documents", "Obsidian Vault")
CHAMADOS_DIR = os.path.join(VAULT_DIR, "Chamados")

def ensure_chamados_dir():
    if not os.path.exists(CHAMADOS_DIR):
        os.makedirs(CHAMADOS_DIR, exist_ok=True)

def find_existing_file(chamado_num):
    if not os.path.exists(CHAMADOS_DIR):
        return None
    clean_num = chamado_num.replace(".", "").strip()
    for filename in os.listdir(CHAMADOS_DIR):
        if not filename.endswith(".md"):
            continue
        fname_clean = filename.replace(".", "")
        if clean_num in fname_clean or chamado_num in filename:
            return os.path.join(CHAMADOS_DIR, filename)
    return None

def parse_implementation_plan(plan_path):
    data = {
        "titulo": "",
        "objetivo": "",
        "modulos": "",
        "codigo": "",
        "branch": "",
        "link_analise": "",
        "lang": "sql"
    }
    if not os.path.exists(plan_path):
        return data

    with open(plan_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    m_title = re.search(r"# 📋 Plano de Diagnóstico e Correção — ([^\n\r]+)", content)
    if m_title:
        data["titulo"] = m_title.group(1).strip()

    m_prob = re.search(r"- \*\*Problema Reportado:\*\*\s*([^\n\r]+)", content)
    if m_prob:
        data["objetivo"] = m_prob.group(1).strip()

    modules = []
    for m in re.finditer(r"#### \[MODIFY\]\s*\[?([a-zA-Z0-9_\-\.]+)(?:\]\(file:[^\)]+\))?", content):
        modules.append(m.group(1).strip())
    if modules:
        data["modulos"] = ", ".join(list(dict.fromkeys(modules)))

    m_code = re.search(r"##### Código Completo da Rotina[^\n\r]*[\r\n]+```([a-zA-Z0-9_\-]+)?[\r\n]+(.*?)```", content, re.DOTALL)
    if m_code:
        data["lang"] = m_code.group(1).strip() if m_code.group(1) else "sql"
        data["codigo"] = m_code.group(2).strip()
    else:
        m_diff = re.search(r"##### Git Diff Explicativo[^\n\r]*[\r\n]+```(?:diff)?[\r\n]+(.*?)```", content, re.DOTALL)
        if m_diff:
            data["lang"] = "diff"
            data["codigo"] = m_diff.group(1).strip()

    m_branch = re.search(r"(?:hotfix|feature)/\([0-9\.]+\)[a-zA-Z0-9\-_]+", content)
    if m_branch:
        data["branch"] = m_branch.group(0).strip()

    # Link da análise (se tiver link do Google Docs ou URL no plano)
    m_doc = re.search(r"(https?://docs\.google\.com/document/[^\s\)\"'>]+)", content)
    if m_doc:
        data["link_analise"] = m_doc.group(1).strip()
    else:
        # Usa o próprio caminho do plano como referência
        data["link_analise"] = plan_path.replace("\\", "/")

    return data

def update_frontmatter_field(content, field, new_value):
    fm_match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", content, re.DOTALL)
    if not fm_match:
        return content
    
    fm_text = fm_match.group(1)
    body_text = fm_match.group(2)
    
    pattern = rf"^({field}:\s*).*$"
    if re.search(pattern, fm_text, re.MULTILINE):
        new_fm = re.sub(pattern, rf"\g<1>{new_value}", fm_text, flags=re.MULTILINE)
    else:
        new_fm = f"{fm_text}\n{field}: {new_value}"
        
    return f"---\n{new_fm}\n---\n{body_text}"

def create_or_sync_card(chamado, cliente, titulo="", objetivo="", modulos="", codigo="", branch="", status="Atuando", sla="Dentro do SLA", pontos=0, link_analise="", plan_path=None):
    ensure_chamados_dir()

    clean_digits = re.sub(r"\D", "", chamado)
    if len(clean_digits) == 6 and "." not in chamado:
        chamado_fmt = f"{clean_digits[:3]}.{clean_digits[3:]}"
    else:
        chamado_fmt = chamado

    card_name = f"{chamado_fmt} - {cliente}"
    target_file = os.path.join(CHAMADOS_DIR, f"{card_name}.md")

    existing_file = find_existing_file(chamado_fmt)
    if existing_file:
        target_file = existing_file

    if plan_path and os.path.exists(plan_path):
        plan_info = parse_implementation_plan(plan_path)
        if not titulo and plan_info["titulo"]:
            titulo = plan_info["titulo"]
        if not objetivo and plan_info["objetivo"]:
            objetivo = plan_info["objetivo"]
        if not modulos and plan_info["modulos"]:
            modulos = plan_info["modulos"]
        if not codigo and plan_info["codigo"]:
            codigo = plan_info["codigo"]
        if not branch and plan_info["branch"]:
            branch = plan_info["branch"]
        if not link_analise and plan_info["link_analise"]:
            link_analise = plan_info["link_analise"]

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    link_display = f"[{link_analise}]({link_analise})" if link_analise else "N/A"

    if os.path.exists(target_file):
        with open(target_file, "r", encoding="utf-8", errors="ignore") as f:
            current_content = f.read()

        updated_content = current_content
        if status:
            updated_content = update_frontmatter_field(updated_content, "status", status)
        if branch:
            updated_content = update_frontmatter_field(updated_content, "branch", f'"{branch}"')
            updated_content = re.sub(r"(\*\*Branch\*\*:\s*)([\r\n])", rf"\g<1>{branch}\2", updated_content)
        if link_analise:
            updated_content = update_frontmatter_field(updated_content, "link_analise", f'"{link_analise}"')
            if "**Documento de Análise**:" in updated_content:
                updated_content = re.sub(r"(\*\*Documento de Análise\*\*:\s*).*?([\r\n])", rf"\g<1>{link_display}\2", updated_content)
            else:
                updated_content = re.sub(
                    r"(## [^\n\r]*Contexto[^\n\r]*[\r\n]+)",
                    rf"\g<1>- **Documento de Análise**: {link_display}\n",
                    updated_content
                )

        with open(target_file, "w", encoding="utf-8") as f:
            f.write(updated_content)

        print(f"UPDATED: {target_file}")
        return target_file

    content = f"""---
chamado: {card_name}
titulo: {titulo}
status: {status}
data_inicio: {now_str}
pontos: {pontos}
cliente: {cliente}
sla: {sla}
commit_hash: ""
tem_evidencia: false
link_analise: "{link_analise}"
branch: "{branch}"
tags:
  - chamado
---

## 🎯 Contexto / Descrição do Chamado
- **Documento de Análise**: {link_display}
- **Objetivo**: {objetivo if objetivo else "N/A"}
- **Descrição detalhada**: N/A

## 🔍 Análise Técnica & Desenvolvimento
- **Telas / Módulos envolvidos**: {modulos if modulos else "N/A"}
- **Regras de Negócio**: 

```sql
{codigo if codigo else "-- Código ou regras de negócio"}
```

## 🚀 Commit & Deploy
- [ ] Build local executada com sucesso
- [ ] Testes unitários/integrados validados
- **Branch**: {branch}
- **Hash do Commit**: 

## 📸 Evidências & Testes
- **Prints e Resultados**:
  - ![[Pasted image...]]
"""
    with open(target_file, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"CREATED: {target_file}")
    return target_file

def update_status(chamado, new_status, commit_hash="", branch="", link_analise=""):
    ensure_chamados_dir()
    existing_file = find_existing_file(chamado)
    if not existing_file:
        print(f"ERROR: Chamado {chamado} não encontrado em {CHAMADOS_DIR}", file=sys.stderr)
        sys.exit(1)

    with open(existing_file, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    updated = update_frontmatter_field(content, "status", new_status)
    if commit_hash:
        updated = update_frontmatter_field(updated, "commit_hash", f'"{commit_hash}"')
        updated = re.sub(r"(\*\*Hash do Commit\*\*:\s*)([\r\n])", rf"\g<1>{commit_hash}\2", updated)
    if branch:
        updated = update_frontmatter_field(updated, "branch", f'"{branch}"')
        updated = re.sub(r"(\*\*Branch\*\*:\s*)([\r\n])", rf"\g<1>{branch}\2", updated)
    if link_analise:
        updated = update_frontmatter_field(updated, "link_analise", f'"{link_analise}"')
        link_display = f"[{link_analise}]({link_analise})" if link_analise else "N/A"
        if "**Documento de Análise**:" in updated:
            updated = re.sub(r"(\*\*Documento de Análise\*\*:\s*).*?([\r\n])", rf"\g<1>{link_display}\2", updated)

    with open(existing_file, "w", encoding="utf-8") as f:
        f.write(updated)

    print(f"STATUS_UPDATED: {existing_file} -> {new_status}")
    return existing_file

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sincronizador de Chamados com Obsidian Projects")
    subparsers = parser.add_subparsers(dest="command")

    sync_p = subparsers.add_parser("sync", help="Cria ou atualiza card de chamado")
    sync_p.add_argument("--chamado", required=True, help="Número do chamado (ex: 566418 ou 566.418)")
    sync_p.add_argument("--cliente", default="Solus", help="Nome do cliente (ex: Athena, Limeira, Solus)")
    sync_p.add_argument("--titulo", default="", help="Título do chamado")
    sync_p.add_argument("--objetivo", default="", help="Objetivo/Problema do chamado")
    sync_p.add_argument("--modulos", default="", help="Telas ou módulos envolvidos")
    sync_p.add_argument("--codigo", default="", help="Bloco de código relevante")
    sync_p.add_argument("--branch", default="", help="Branch do Git")
    sync_p.add_argument("--status", default="Atuando", help="Status: Atuando, Aguardando Evidência, PR aberto, Finalizado")
    sync_p.add_argument("--sla", default="Dentro do SLA", help="Status SLA")
    sync_p.add_argument("--pontos", type=int, default=0, help="Pontuação do chamado")
    sync_p.add_argument("--link-analise", default="", help="Link direto para o documento de análise (Google Docs / Artifact)")
    sync_p.add_argument("--plan", default=None, help="Caminho do arquivo implementation_plan.md")

    status_p = subparsers.add_parser("status", help="Atualiza apenas o status de um chamado existente")
    status_p.add_argument("--chamado", required=True, help="Número do chamado")
    status_p.add_argument("--status", required=True, help="Novo status")
    status_p.add_argument("--commit", default="", help="Hash do commit (opcional)")
    status_p.add_argument("--branch", default="", help="Branch (opcional)")
    status_p.add_argument("--link-analise", default="", help="Link para o documento de análise (opcional)")

    args = parser.parse_args()

    if args.command == "sync":
        create_or_sync_card(
            chamado=args.chamado,
            cliente=args.cliente,
            titulo=args.titulo,
            objetivo=args.objetivo,
            modulos=args.modulos,
            codigo=args.codigo,
            branch=args.branch,
            status=args.status,
            sla=args.sla,
            pontos=args.pontos,
            link_analise=args.link_analise,
            plan_path=args.plan
        )
    elif args.command == "status":
        update_status(
            chamado=args.chamado,
            new_status=args.status,
            commit_hash=args.commit,
            branch=args.branch,
            link_analise=args.link_analise
        )
    else:
        parser.print_help()
