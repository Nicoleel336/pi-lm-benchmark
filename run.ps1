$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "========================================"
Write-Host " PIAUI LLM LAB"
Write-Host "========================================"
Write-Host ""

$venvPython = Join-Path $PWD ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    Write-Host "Ambiente virtual nao encontrado." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Execute primeiro:"
    Write-Host ""
    Write-Host "    .\setup.ps1"
    Write-Host ""
    exit 1
}

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "Ollama nao encontrado." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path "app.py")) {
    Write-Host "app.py nao encontrado." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path "benchmark_piaui.csv")) {
    Write-Host "benchmark_piaui.csv nao encontrado." -ForegroundColor Red
    exit 1
}

Write-Host "Verificando Ollama..."

try {
    Invoke-RestMethod `
        -Uri "http://localhost:11434/api/tags" `
        -Method Get `
        -TimeoutSec 5 *> $null
}
catch {
    Write-Host ""
    Write-Host "A API do Ollama ainda nao respondeu." -ForegroundColor Yellow
    Write-Host "Tentando iniciar o Ollama..."

    Start-Process "ollama" -ArgumentList "serve" -WindowStyle Hidden

    Start-Sleep -Seconds 3
}

Write-Host ""
Write-Host "Abrindo aplicacao..."
Write-Host ""
Write-Host "Endereco:"
Write-Host "http://localhost:8501"
Write-Host ""

& $venvPython -m streamlit run app.py