# Piauí LLM Lab

Aplicação Web desenvolvida em **Python + Streamlit** para comparar três modelos de linguagem executados localmente com o **Ollama**.

O benchmark utiliza **10 questões de múltipla escolha sobre o Estado do Piauí**, com cinco alternativas por questão. Cada modelo responde exatamente às mesmas perguntas e a principal métrica utilizada é a **acurácia**.

## Modelos sugeridos

- `llama3.2:3b` — Meta
- `qwen3.5:4b` — Alibaba
- `gemma3:4b` — Google

A aplicação consulta automaticamente os modelos instalados no Ollama e permite selecionar três deles para executar o benchmark.

---

## Requisitos

Antes de executar a aplicação, instale:

- **Python 3.12 ou superior**
- **Ollama**
- Aproximadamente **10 GB de espaço livre** para os modelos
- Recomendado: **16 GB de RAM ou mais**

> A GPU dedicada não é obrigatória. O Ollama também pode executar os modelos pela CPU, porém a inferência pode ser mais lenta.

---

## Estrutura do projeto

```text
ollama_piaui_benchmark/
├── app.py
├── benchmark_piaui.csv
├── requirements.txt
├── setup.ps1
├── run.ps1
├── README.md
└── .streamlit/
    └── config.toml
```

- `app.py`: aplicação Web e lógica do benchmark.
- `benchmark_piaui.csv`: perguntas, alternativas, gabaritos e fontes.
- `requirements.txt`: dependências Python.
- `setup.ps1`: configura o ambiente, instala dependências e baixa os modelos sugeridos.
- `run.ps1`: inicia o Ollama, quando necessário, e executa a aplicação.
- `.streamlit/config.toml`: configurações visuais da aplicação.

---

## Como rodar a aplicação

### Opção 1: execução automática no Windows

Esta é a forma mais simples de preparar e executar o projeto.

1. Instale o **Python 3.12 ou superior**.
2. Instale o **Ollama**.
3. Abra o PowerShell na pasta do projeto.
4. Se necessário, libere a execução de scripts apenas para esta sessão:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

5. Execute o script de configuração:

```powershell
.\setup.ps1
```

Esse script cria o ambiente virtual `.venv`, instala as dependências do `requirements.txt`, verifica o Ollama e baixa os modelos:

```text
llama3.2:3b
qwen3.5:4b
gemma3:4b
```

6. Depois que a configuração terminar, rode a aplicação:

```powershell
.\run.ps1
```

7. Abra o endereço exibido no terminal:

```text
http://localhost:8501
```

Para encerrar a aplicação, volte ao terminal e pressione `Ctrl + C`.

---

### Opção 2: execução manual

Use esta opção se preferir executar cada etapa manualmente.

#### 1. Instalar o Ollama

Instale o Ollama no computador e, em seguida, abra o PowerShell para verificar a instalação:

```powershell
ollama --version
```

Liste os modelos já instalados:

```powershell
ollama list
```

---

#### 2. Baixar os modelos

No PowerShell, execute:

```powershell
ollama pull llama3.2:3b
ollama pull qwen3.5:4b
ollama pull gemma3:4b
```

Depois, confirme:

```powershell
ollama list
```

Os três modelos devem aparecer na lista.

---

#### 3. Criar um ambiente virtual Python

Abra o terminal na pasta do projeto:

```powershell
cd "caminho\para\ollama_piaui_benchmark"
```

Crie o ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente:

```powershell
.\.venv\Scripts\Activate.ps1
```

Após a ativação, o terminal deverá mostrar algo semelhante a:

```text
(.venv) PS C:\...
```

---

#### 4. Instalar as dependências

Com o ambiente virtual ativado:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Caso o arquivo `requirements.txt` não esteja disponível, instale diretamente:

```powershell
python -m pip install streamlit requests
```

Para conferir se o Streamlit foi instalado no Python correto:

```powershell
python -c "import streamlit; print(streamlit.__version__)"
```

---

#### 5. Executar a aplicação

Com o ambiente virtual ativado e o Ollama em execução:

```powershell
python -m streamlit run app.py
```

O Streamlit exibirá um endereço local, normalmente:

```text
http://localhost:8501
```

Abra esse endereço no navegador.

> Não execute a aplicação apenas com `python app.py`. Aplicações Streamlit devem ser iniciadas com `streamlit run` ou `python -m streamlit run`.

---

## Usar a aplicação

Na interface:

1. Verifique se o Ollama foi detectado.
2. Selecione exatamente **três modelos** na barra lateral.
3. Consulte as questões na aba **Questões**, se desejar.
4. Abra a aba **Visão geral**.
5. Clique em **Executar benchmark**.
6. Aguarde as 30 inferências serem concluídas.
7. Abra a aba **Resultados** para visualizar o ranking.

A aplicação executa:

```text
3 modelos × 10 questões = 30 inferências
```

---

## Metodologia do benchmark

Para tornar a comparação mais justa:

- os três modelos recebem exatamente as mesmas questões;
- o mesmo prompt é utilizado para todos;
- cada questão é enviada em uma requisição independente;
- a temperatura é configurada como `0`;
- os modelos não recebem o gabarito;
- as fontes do CSV não são enviadas aos modelos;
- não é utilizada pesquisa na Web;
- a resposta é restringida às alternativas `A`, `B`, `C`, `D` ou `E`.

A métrica principal é:

```text
Acurácia = número de respostas corretas / número total de questões × 100
```

Como o benchmark possui 10 questões:

```text
10 acertos = 100%
9 acertos  = 90%
8 acertos  = 80%
7 acertos  = 70%
...
```

Além da acurácia, a aplicação mostra o tempo médio de resposta apenas como informação complementar.

---

## Exportar os resultados

Após a execução do benchmark, a aplicação permite baixar os resultados em um arquivo CSV.

O arquivo contém:

- modelo;
- número da questão;
- categoria;
- resposta fornecida;
- gabarito;
- indicação de acerto ou erro;
- tempo de resposta;
- eventuais erros de execução.

---

## Problemas comuns

### `ModuleNotFoundError: No module named 'streamlit'`

Isso geralmente significa que o Streamlit foi instalado em outro Python.

Verifique qual Python está sendo utilizado:

```powershell
python -c "import sys; print(sys.executable)"
```

Instale o Streamlit usando exatamente esse Python:

```powershell
python -m pip install streamlit requests
```

Depois execute:

```powershell
python -m streamlit run app.py
```

---

### Ollama não foi detectado

Teste:

```powershell
ollama --version
ollama list
```

Se o comando não existir, instale o Ollama.

Se os modelos não aparecerem, execute novamente:

```powershell
ollama pull llama3.2:3b
ollama pull qwen3.5:4b
ollama pull gemma3:4b
```

---

### A aplicação está lenta

A velocidade depende do hardware disponível.

Em computadores sem GPU dedicada, os modelos podem ser executados pela CPU, mas o processamento pode levar mais tempo.

Fechar programas que consomem muita memória antes de executar o benchmark pode ajudar.

---

## Encerrar a aplicação

No terminal onde o Streamlit está executando, pressione:

```text
Ctrl + C
```

---

## Observação

Toda a inferência dos modelos é realizada **localmente pelo Ollama**. A aplicação não depende de APIs externas de LLM para executar o benchmark.
