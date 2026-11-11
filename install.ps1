# ==============================================================================
# Script de Instalação Automática das Skills Solus Saúde no Antigravity
# ==============================================================================

Write-Host "Iniciando a instalacao das Solus AI Skills..." -ForegroundColor Cyan

$geminiConfig = Join-Path $env:USERPROFILE ".gemini\config"
$targetSkills = Join-Path $geminiConfig "skills"
$targetScripts = Join-Path $geminiConfig "scripts"

if (!(Test-Path $targetSkills)) {
    New-Item -ItemType Directory -Force -Path $targetSkills | Out-Null
}
if (!(Test-Path $targetScripts)) {
    New-Item -ItemType Directory -Force -Path $targetScripts | Out-Null
}

# 1. Copiar Skills
$sourceSkills = Join-Path $PSScriptRoot "skills"
Get-ChildItem -Path $sourceSkills -Directory | ForEach-Object {
    $dest = Join-Path $targetSkills $_.Name
    Copy-Item -Path $_.FullName -Destination $dest -Recurse -Force
    Write-Host " [OK] Skill instalada: $($_.Name)" -ForegroundColor Green
}

# 2. Copiar Scripts
$sourceScripts = Join-Path $PSScriptRoot "scripts"
if (Test-Path $sourceScripts) {
    Get-ChildItem -Path $sourceScripts -File | ForEach-Object {
        $dest = Join-Path $targetScripts $_.Name
        Copy-Item -Path $_.FullName -Destination $dest -Force
        Write-Host " [OK] Script instalado: $($_.Name)" -ForegroundColor Green
    }
}

# 3. Template do Notion Config
$targetNotionConfig = Join-Path $geminiConfig "notion_config.json"
if (!(Test-Path $targetNotionConfig)) {
    $exampleConfig = Join-Path $PSScriptRoot "notion_config.example.json"
    if (Test-Path $exampleConfig) {
        Copy-Item -Path $exampleConfig -Destination $targetNotionConfig
        Write-Host " [INFO] Arquivo de configuracao do Notion criado em: $targetNotionConfig" -ForegroundColor Yellow
        Write-Host "        Preencha seu token e database_id se desejar utilizar a sincronizacao." -ForegroundColor Yellow
    }
}

# 4. Diretrizes Globais e Memoria (GEMINI.md e AGENTS.md)
@("GEMINI.md", "AGENTS.md") | ForEach-Object {
    $src = Join-Path $PSScriptRoot $_
    if (Test-Path $src) {
        Copy-Item -Path $src -Destination $geminiConfig -Force
        Write-Host " [OK] Diretriz global instalada: $_" -ForegroundColor Green
    }
}

Write-Host "`nTodas as skills foram instaladas com sucesso!" -ForegroundColor Cyan
Write-Host "O Antigravity ja reconhece os novos comandos e padroes corporativos da Solus Saude.`n" -ForegroundColor Green
