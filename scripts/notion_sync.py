import os
import sys
import json
import re
import urllib.request
import urllib.error

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".gemini", "config", "notion_config.json")

def load_config():
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(f"Config not found at {CONFIG_PATH}")
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def parse_inline(text):
    """Parses basic markdown (bold, inline code, links) into Notion rich_text objects."""
    if not text:
        return []
    
    # Split text into tokens: `code`, **bold**, [link text](url), plain
    pattern = re.compile(r'(`[^`]+`|\*\*[^*]+\*\*|\[([^\]]+)\]\(([^)]+)\))')
    parts = []
    last_idx = 0
    
    for match in pattern.finditer(text):
        start, end = match.span()
        if start > last_idx:
            plain = text[last_idx:start]
            if plain:
                parts.append({"type": "text", "text": {"content": plain[:2000]}})
        token = match.group(0)
        if token.startswith("`") and token.endswith("`"):
            parts.append({
                "type": "text",
                "text": {"content": token[1:-1][:2000]},
                "annotations": {"code": True}
            })
        elif token.startswith("**") and token.endswith("**"):
            parts.append({
                "type": "text",
                "text": {"content": token[2:-2][:2000]},
                "annotations": {"bold": True}
            })
        elif match.group(2) and match.group(3):
            link_text = match.group(2)[:2000]
            url = match.group(3).strip()
            if url.startswith("http://") or url.startswith("https://"):
                parts.append({
                    "type": "text",
                    "text": {"content": link_text, "link": {"url": url[:2000]}}
                })
            else:
                parts.append({
                    "type": "text",
                    "text": {"content": link_text},
                    "annotations": {"code": True}
                })
        last_idx = end
        
    if last_idx < len(text):
        plain = text[last_idx:]
        if plain:
            parts.append({"type": "text", "text": {"content": plain[:2000]}})
            
    if not parts:
        parts.append({"type": "text", "text": {"content": text[:2000]}})
    return parts

def markdown_to_blocks(md_content):
    lines = md_content.splitlines()
    blocks = []
    i = 0
    n = len(lines)
    
    while i < n:
        line = lines[i]
        stripped = line.strip()
        
        # Blank line
        if not stripped:
            i += 1
            continue
            
        # Divider
        if stripped in ["---", "***", "___"]:
            blocks.append({"object": "block", "type": "divider", "divider": {}})
            i += 1
            continue
            
        # Code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip().lower()
            lang_map = {
                "delphi": "pascal",
                "pascal": "pascal",
                "sql": "sql",
                "bash": "bash",
                "shell": "bash",
                "powershell": "powershell",
                "diff": "diff",
                "json": "json",
                "markdown": "markdown"
            }
            code_lang = lang_map.get(lang, "plain text")
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1 # skip closing ```
            code_content = "\n".join(code_lines)[:2000]
            blocks.append({
                "object": "block",
                "type": "code",
                "code": {
                    "rich_text": [{"type": "text", "text": {"content": code_content}}],
                    "language": code_lang
                }
            })
            continue
            
        # Table
        if stripped.startswith("|") and stripped.endswith("|"):
            table_lines = []
            while i < n and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                row = lines[i].strip()
                # Check if it's separator row |---|---|
                if not re.match(r'^\|(\s*:?-+:?\s*\|)+$', row):
                    cells = [c.strip() for c in row[1:-1].split("|")]
                    table_lines.append(cells)
                i += 1
            if table_lines:
                width = max(len(r) for r in table_lines)
                table_rows = []
                for r in table_lines:
                    while len(r) < width:
                        r.append("")
                    cell_objs = [[{"type": "text", "text": {"content": c[:2000]}}] for c in r]
                    table_rows.append({
                        "type": "table_row",
                        "table_row": {"cells": cell_objs}
                    })
                blocks.append({
                    "object": "block",
                    "type": "table",
                    "table": {
                        "table_width": width,
                        "has_column_header": True,
                        "has_row_header": False,
                        "children": table_rows[:100]
                    }
                })
            continue

        # Headings
        if stripped.startswith("# "):
            blocks.append({
                "object": "block",
                "type": "heading_1",
                "heading_1": {"rich_text": parse_inline(stripped[2:])}
            })
            i += 1
            continue
        elif stripped.startswith("## "):
            blocks.append({
                "object": "block",
                "type": "heading_2",
                "heading_2": {"rich_text": parse_inline(stripped[3:])}
            })
            i += 1
            continue
        elif stripped.startswith("### "):
            blocks.append({
                "object": "block",
                "type": "heading_3",
                "heading_3": {"rich_text": parse_inline(stripped[4:])}
            })
            i += 1
            continue

        # Callouts / Blockquotes
        if stripped.startswith("> "):
            quote_text = stripped[2:].strip()
            # Check for Alert syntax: > [!NOTE], > [!WARNING], > [!TIP]
            alert_match = re.match(r'^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$', quote_text, re.IGNORECASE)
            icon = "📌"
            callout_text = quote_text
            if alert_match:
                atype = alert_match.group(1).upper()
                rem = alert_match.group(2)
                icon_map = {"NOTE": "ℹ️", "TIP": "💡", "IMPORTANT": "❗", "WARNING": "⚠️", "CAUTION": "🛑"}
                icon = icon_map.get(atype, "📌")
                callout_text = f"**{atype}:** {rem}" if rem else f"**{atype}**"
                
            blocks.append({
                "object": "block",
                "type": "callout",
                "callout": {
                    "rich_text": parse_inline(callout_text),
                    "icon": {"type": "emoji", "emoji": icon}
                }
            })
            i += 1
            continue

        # Bullet list item
        if stripped.startswith("* ") or stripped.startswith("- "):
            blocks.append({
                "object": "block",
                "type": "bulleted_list_item",
                "bulleted_list_item": {"rich_text": parse_inline(stripped[2:])}
            })
            i += 1
            continue

        # Numbered list item
        num_match = re.match(r'^\d+\.\s+(.*)$', stripped)
        if num_match:
            blocks.append({
                "object": "block",
                "type": "numbered_list_item",
                "numbered_list_item": {"rich_text": parse_inline(num_match.group(1))}
            })
            i += 1
            continue

        # Normal paragraph
        blocks.append({
            "object": "block",
            "type": "paragraph",
            "paragraph": {"rich_text": parse_inline(stripped)}
        })
        i += 1

    return blocks

def create_notion_page(md_path, chamado_num, titulo, modulo="Estrutural", status="Implementado e Validado", tipo="Bug", branch=""):
    config = load_config()
    token = config["token"]
    database_id = config["database_id"]

    with open(md_path, "r", encoding="utf-8") as f:
        md_content = f.read()

    blocks = markdown_to_blocks(md_content)

    headers = {
        "Authorization": f"Bearer {token}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }

    # Initial 90 blocks in creation
    first_batch = blocks[:90]
    remaining = blocks[90:]

    payload = {
        "parent": {"database_id": database_id},
        "properties": {
            "Chamado": {"title": [{"text": {"content": f"#{chamado_num} — {titulo}"}}]},
            "Número": {"number": int(chamado_num)},
            "Módulo": {"select": {"name": modulo}},
            "Status": {"select": {"name": status}},
            "Tipo": {"select": {"name": tipo}},
            "Branch": {"rich_text": [{"text": {"content": branch}}]} if branch else {"rich_text": []},
            "Data": {"date": {"start": "2026-10-16"}}
        },
        "children": first_batch
    }

    req = urllib.request.Request("https://api.notion.com/v1/pages", data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as resp:
            page = json.loads(resp.read().decode())
            page_id = page["id"]
            page_url = page.get("url", "")
    except urllib.error.HTTPError as e:
        err_msg = e.read().decode()
        print(f"HTTP Error {e.code}: {err_msg}", file=sys.stderr)
        raise

    # Append remaining blocks in chunks of 90
    while remaining:
        batch = remaining[:90]
        remaining = remaining[90:]
        append_payload = {"children": batch}
        req_append = urllib.request.Request(
            f"https://api.notion.com/v1/blocks/{page_id}/children",
            data=json.dumps(append_payload).encode("utf-8"),
            headers=headers,
            method="PATCH"
        )
        with urllib.request.urlopen(req_append) as resp:
            pass

    return page_url

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python notion_sync.py <md_file_path> <chamado_num> [titulo] [modulo] [status] [tipo] [branch]")
        sys.exit(1)

    md_path = sys.argv[1]
    chamado_num = sys.argv[2]
    titulo = sys.argv[3] if len(sys.argv) > 3 else "Análise Técnica e Diagnóstico"
    modulo = sys.argv[4] if len(sys.argv) > 4 else "Estrutural"
    status = sys.argv[5] if len(sys.argv) > 5 else "Implementado e Validado"
    tipo = sys.argv[6] if len(sys.argv) > 6 else "Bug"
    branch = sys.argv[7] if len(sys.argv) > 7 else ""

    url = create_notion_page(md_path, chamado_num, titulo, modulo, status, tipo, branch)
    print(f"PAGE_URL: {url}")
