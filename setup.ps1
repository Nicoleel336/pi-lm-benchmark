$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "========================================"
Write-Host " PIAUI LLM LAB - CONFIGURACAO"
Write-Host "========================================"
Write-Host ""

# ------------------------------------------------------------
# Localiza o Python
# ------------------------------------------------------------

$pythonCommand = $null

if (Get-Command py -ErrorAction SilentlyContinue) {
    try {
        py -3.12 --version *> $null
        $pythonCommand = "py -3.12"
    }
    catch {
        $pythonCommand = "py"
    }
}
elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonCommand = "python"
}
else {
    Write-Host "ERRO: Python nao foi encontrado." -ForegroundColor Red
    Write-Host ""
    Write-Host "Instale Python 3.12 ou superior e execute novamente."
    exit 1
}

Write-Host "Python encontrado: $pythonCommand" -ForegroundColor Green

# ------------------------------------------------------------
# Cria ambiente virtual
# ------------------------------------------------------------

if (-not (Test-Path ".venv")) {
    Write-Host ""
    Write-Host "Criando ambiente virtual..."

    if ($pythonCommand -eq "py -3.12") {
        py -3.12 -m venv .venv
    }
    elseif ($pythonCommand -eq "py") {
        py -m venv .venv
    }
    else {
        python -m venv .venv
    }

    Write-Host "Ambiente virtual criado." -ForegroundColor Green
}
else {
    Write-Host "Ambiente virtual existente encontrado." -ForegroundColor Green
}

$venvPython = Join-Path $PWD ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    Write-Host "ERRO: Python do ambiente virtual nao foi encontrado." -ForegroundColor Red
    exit 1
}

# ------------------------------------------------------------
# Atualiza pip
# ------------------------------------------------------------

Write-Host ""
Write-Host "Atualizando pip..."

& $venvPython -m pip install --upgrade pip

# ------------------------------------------------------------
# Instala dependencias
# ------------------------------------------------------------

if (-not (Test-Path "requirements.txt")) {
    Write-Host "ERRO: requirements.txt nao encontrado." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Instalando dependencias..."

& $venvPython -m pip install -r requirements.txt

# ------------------------------------------------------------
# Valida dependencias
# ------------------------------------------------------------

Write-Host ""
Write-Host "Validando ambiente Python..."

& $venvPython -c "import streamlit, requests; print('Streamlit:', streamlit.__version__); print('Requests:', requests.__version__)"

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERRO: Falha na validacao das dependencias." -ForegroundColor Red
    exit 1
}

Write-Host "Dependencias Python OK." -ForegroundColor Green

# ------------------------------------------------------------
# Verifica Ollama
# ------------------------------------------------------------

Write-Host ""
Write-Host "Verificando Ollama..."

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host ""
    Write-Host "O Ollama nao foi encontrado." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Instale o Ollama antes de executar o benchmark."
    Write-Host "Depois execute novamente:"
    Write-Host ""
    Write-Host "    .\setup.ps1"
    Write-Host ""
    exit 1
}

ollama --version

Write-Host "Ollama encontrado." -ForegroundColor Green

# ------------------------------------------------------------
# Modelos necessários
# ------------------------------------------------------------

$models = @(
    "llama3.2:3b",
    "qwen3.5:4b",
    "gemma3:4b"
)

Write-Host ""
Write-Host "Verificando modelos..."

$installedModels = ollama list

foreach ($model in $models) {

    if ($installedModels -match [regex]::Escape($model)) {
        Write-Host "OK: $model" -ForegroundColor Green
    }
    else {
        Write-Host ""
        Write-Host "Modelo nao encontrado: $model" -ForegroundColor Yellow
        Write-Host "Baixando..."

        ollama pull $model

        if ($LASTEXITCODE -ne 0) {
            Write-Host "ERRO ao baixar $model." -ForegroundColor Red
            exit 1
        }

        Write-Host "Modelo instalado: $model" -ForegroundColor Green
    }
}

# ------------------------------------------------------------
# Verifica benchmark
# ------------------------------------------------------------

if (-not (Test-Path "benchmark_piaui.csv")) {
    Write-Host ""
    Write-Host "ERRO: benchmark_piaui.csv nao encontrado." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path "app.py")) {
    Write-Host ""
    Write-Host "ERRO: app.py nao encontrado." -ForegroundColor Red
    exit 1
}

# ------------------------------------------------------------
# Final
# ------------------------------------------------------------

Write-Host ""
Write-Host "========================================"
Write-Host " CONFIGURACAO CONCLUIDA"
Write-Host "========================================"
Write-Host ""
Write-Host "Para executar:"
Write-Host ""
Write-Host "    .\run.ps1"
Write-Host ""