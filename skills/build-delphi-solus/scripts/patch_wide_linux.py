import sys
import os

def patch_wide_linux(repo_or_file_path):
    if os.path.isdir(repo_or_file_path):
        target_file = os.path.join(repo_or_file_path, "node_modules", "workflows", "src", "APIs", "wide_linux.py")
    else:
        target_file = repo_or_file_path

    if not os.path.exists(target_file):
        print(f"Erro: Arquivo não encontrado: {target_file}")
        return False

    with open(target_file, "r", encoding="utf-8") as f:
        content = f.read()

    if "detected_encoding" in content or "utf-8-sig" in content:
        print(f"Arquivo já possui o patch de encoding: {target_file}")
        return True

    target_block = """                    try:
                        with open(file_path) as f: # pylint: disable=unspecified-encoding
                            lines = f.readlines()
                    except UnicodeDecodeError:
                        print("Erro ao converter o arquivo, valide o encoding")
                        print("Arquivo: " + path+"\\\\"+name)
                        continue

                    for i in range(len(lines)): # pylint: disable=consider-using-enumerate
                        for i_dict, v_dict in replace_list.items():
                            lines[i] = lines[i].replace(i_dict, v_dict)

                    with open(file_path, "w") as f: # pylint: disable=unspecified-encoding
                        f.writelines(lines)"""

    replacement_block = """                    has_bom = False
                    try:
                        with open(file_path, "rb") as fb:
                            has_bom = fb.read(3) == b"\\xef\\xbb\\xbf"
                    except Exception:
                        continue

                    lines = None
                    detected_encoding = None
                    if has_bom:
                        try:
                            with open(file_path, encoding="utf-8-sig") as f:
                                lines = f.readlines()
                            detected_encoding = "utf-8-sig"
                        except UnicodeDecodeError:
                            lines = None
                    else:
                        for enc in ["utf-8", "cp1252", "iso-8859-1"]:
                            try:
                                with open(file_path, encoding=enc) as f:
                                    lines = f.readlines()
                                detected_encoding = enc
                                break
                            except UnicodeDecodeError:
                                continue

                    if lines is None:
                        print("Erro ao converter o arquivo, valide o encoding")
                        print("Arquivo: " + path + "\\\\" + name)
                        continue

                    for i in range(len(lines)): # pylint: disable=consider-using-enumerate
                        for i_dict, v_dict in replace_list.items():
                            lines[i] = lines[i].replace(i_dict, v_dict)

                    with open(file_path, "w", encoding=detected_encoding) as f:
                        f.writelines(lines)"""

    normalized_content = content.replace("\r\n", "\n")
    normalized_target = target_block.replace("\r\n", "\n")

    if normalized_target not in normalized_content:
        print("Erro: Bloco original não localizado em wide_linux.py")
        return False

    backup_file = target_file + ".bak"
    if not os.path.exists(backup_file):
        with open(backup_file, "w", encoding="utf-8") as bf:
            bf.write(content)

    new_content = normalized_content.replace(normalized_target, replacement_block.replace("\r\n", "\n"))
    if "\r\n" in content:
        new_content = new_content.replace("\n", "\r\n")

    with open(target_file, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Sucesso: Patch aplicado com sucesso em {target_file}")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: py patch_wide_linux.py <caminho_repositorio_ou_arquivo>")
        sys.exit(1)
    success = patch_wide_linux(sys.argv[1])
    sys.exit(0 if success else 1)
