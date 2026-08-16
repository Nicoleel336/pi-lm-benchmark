from __future__ import annotations

import csv
import io
import json
import time
from html import escape
from pathlib import Path
from typing import Any

import requests
import streamlit as st


OLLAMA_BASE_URL = "http://localhost:11434"
BENCHMARK_FILE = Path(__file__).with_name("benchmark_piaui.csv")
VALID_ANSWERS = {"A", "B", "C", "D", "E"}

PREFERRED_MODELS = [
    "llama3.2:3b",
    "qwen3.5:4b",
    "gemma3:4b",
]

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {
            "type": "string",
            "enum": ["A", "B", "C", "D", "E"],
        }
    },
    "required": ["answer"],
    "additionalProperties": False,
}


# ---------------------------------------------------------------------------
# Visual identity
# ---------------------------------------------------------------------------

def inject_css() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg: #fffaf8;
            --surface: #ffffff;
            --surface-soft: #fff4f7;
            --text: #302b3a;
            --muted: #716a7d;
            --lavender: #8b7bb8;
            --lavender-soft: #eee9fb;
            --pink: #d9779b;
            --pink-soft: #fde8f0;
            --peach: #e9956a;
            --peach-soft: #fff0e7;
            --mint: #5f9d8a;
            --mint-soft: #e7f6f0;
            --border: #eadfe7;
            --shadow: 0 10px 30px rgba(83, 65, 92, 0.08);
        }

        .stApp {
            background:
                radial-gradient(circle at 8% 5%, rgba(238, 233, 251, 0.95), transparent 28%),
                radial-gradient(circle at 92% 7%, rgba(253, 232, 240, 0.90), transparent 25%),
                linear-gradient(180deg, #fffaf8 0%, #fffdfc 100%);
            color: var(--text);
        }

        .block-container {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 4rem;
        }

        h1, h2, h3 {
            color: var(--text);
            letter-spacing: -0.02em;
        }

        [data-testid="stSidebar"] {
            background: rgba(255, 255, 255, 0.82);
            border-right: 1px solid var(--border);
        }

        [data-testid="stSidebar"] .block-container {
            padding-top: 1.7rem;
        }

        .hero {
            background: linear-gradient(135deg, rgba(255,255,255,0.94), rgba(255,244,247,0.94));
            border: 1px solid var(--border);
            border-radius: 28px;
            padding: 2rem 2.2rem;
            box-shadow: var(--shadow);
            margin-bottom: 1.1rem;
            position: relative;
            overflow: hidden;
        }

        .hero::after {
            content: "✦";
            position: absolute;
            right: 2rem;
            top: 1rem;
            font-size: 4.4rem;
            color: rgba(139, 123, 184, 0.12);
            transform: rotate(12deg);
        }

        .eyebrow {
            display: inline-flex;
            align-items: center;
            gap: .45rem;
            padding: .42rem .78rem;
            border-radius: 999px;
            background: var(--lavender-soft);
            color: #65568f;
            font-size: .82rem;
            font-weight: 700;
            margin-bottom: .9rem;
        }

        .hero-title {
            margin: 0;
            font-size: clamp(2rem, 4vw, 3.1rem);
            line-height: 1.04;
            font-weight: 800;
            color: #302b3a;
            max-width: 760px;
        }

        .hero-subtitle {
            margin: .9rem 0 0 0;
            color: var(--muted);
            font-size: 1.02rem;
            line-height: 1.7;
            max-width: 800px;
        }

        .info-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: .9rem;
            margin: 1.1rem 0 1.5rem 0;
        }

        .info-card {
            background: rgba(255,255,255,.9);
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 1rem 1.1rem;
            box-shadow: 0 6px 22px rgba(83,65,92,.05);
        }

        .info-card .number {
            font-size: 1.45rem;
            font-weight: 800;
            color: #4d445b;
            margin-bottom: .12rem;
        }

        .info-card .label {
            font-size: .83rem;
            color: var(--muted);
        }

        .section-card {
            background: rgba(255,255,255,.92);
            border: 1px solid var(--border);
            border-radius: 24px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 7px 24px rgba(83,65,92,.055);
            margin-bottom: 1rem;
        }

        .section-title {
            display: flex;
            align-items: center;
            gap: .55rem;
            font-size: 1.05rem;
            font-weight: 800;
            color: #3c3448;
            margin-bottom: .45rem;
        }

        .muted {
            color: var(--muted);
        }

        .model-pill {
            display: inline-flex;
            align-items: center;
            gap: .45rem;
            background: var(--lavender-soft);
            color: #5e5085;
            border: 1px solid #ded4f6;
            border-radius: 999px;
            padding: .42rem .72rem;
            margin: .16rem .18rem .16rem 0;
            font-size: .85rem;
            font-weight: 650;
        }

        .status-ok {
            background: var(--mint-soft);
            border: 1px solid #cbeadd;
            color: #386f60;
            padding: .75rem .9rem;
            border-radius: 15px;
            font-size: .9rem;
            margin-bottom: .8rem;
        }

        .question-card {
            background: rgba(255,255,255,.94);
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 1.1rem 1.15rem;
            margin: .65rem 0;
        }

        .question-meta {
            display: flex;
            flex-wrap: wrap;
            gap: .45rem;
            margin-bottom: .7rem;
        }

        .tag {
            display: inline-flex;
            padding: .3rem .58rem;
            border-radius: 999px;
            background: var(--peach-soft);
            color: #9d5d3d;
            font-size: .75rem;
            font-weight: 700;
        }

        .answer-chip {
            display: inline-flex;
            min-width: 28px;
            justify-content: center;
            padding: .22rem .46rem;
            border-radius: 8px;
            background: var(--mint-soft);
            color: #397665;
            font-weight: 800;
        }

        .podium-card {
            border: 1px solid var(--border);
            border-radius: 22px;
            padding: 1.2rem 1.25rem;
            background: rgba(255,255,255,.96);
            box-shadow: var(--shadow);
            height: 100%;
        }

        .podium-rank {
            font-size: .78rem;
            text-transform: uppercase;
            letter-spacing: .08em;
            color: var(--muted);
            font-weight: 800;
        }

        .podium-model {
            font-size: 1.05rem;
            font-weight: 800;
            color: #3b3346;
            margin: .35rem 0 .6rem 0;
            word-break: break-word;
        }

        .podium-score {
            font-size: 2.1rem;
            line-height: 1;
            font-weight: 850;
            color: #6b5a9a;
        }

        .podium-caption {
            color: var(--muted);
            font-size: .82rem;
            margin-top: .35rem;
        }

        .soft-progress {
            width: 100%;
            height: 10px;
            background: #f1ebef;
            border-radius: 999px;
            overflow: hidden;
            margin-top: .8rem;
        }

        .soft-progress > span {
            display: block;
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #b599d6, #e59ab3);
        }

        .winner {
            background: linear-gradient(145deg, #fffefd, #fff1f6);
            border-color: #e8c9d7;
        }

        .category-card {
            border: 1px solid var(--border);
            border-radius: 20px;
            padding: 1rem 1.1rem;
            background: rgba(255,255,255,.96);
            box-shadow: 0 7px 24px rgba(83,65,92,.055);
            height: 100%;
        }

        .category-model {
            color: #3b3346;
            font-size: .98rem;
            font-weight: 800;
            margin-bottom: .75rem;
            word-break: break-word;
        }

        .category-chip {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: .7rem;
            padding: .58rem .68rem;
            border-radius: 14px;
            background: var(--mint-soft);
            border: 1px solid #cbeadd;
            color: #376d5f;
            margin-top: .45rem;
        }

        .category-name {
            font-weight: 800;
            line-height: 1.25;
        }

        .category-score {
            flex: 0 0 auto;
            font-size: .82rem;
            font-weight: 850;
            color: #2f685a;
        }

        .formula-box {
            background: var(--lavender-soft);
            color: #534770;
            border-radius: 16px;
            padding: .9rem 1rem;
            font-size: .94rem;
            margin-top: .8rem;
        }

        div.stButton > button,
        div.stDownloadButton > button {
            border: 0 !important;
            border-radius: 14px !important;
            min-height: 3rem;
            font-weight: 750 !important;
            box-shadow: 0 7px 18px rgba(122, 96, 147, .14);
            transition: transform .15s ease, box-shadow .15s ease;
        }

        div.stButton > button:hover,
        div.stDownloadButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 10px 22px rgba(122, 96, 147, .18);
        }

        div[data-baseweb="select"] > div {
            border-radius: 14px !important;
            border-color: var(--border) !important;
            background-color: rgba(255,255,255,.9) !important;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid var(--border);
            border-radius: 16px;
            overflow: hidden;
        }

        .footer-note {
            text-align: center;
            color: #938b99;
            font-size: .78rem;
            padding-top: 1.8rem;
        }

        @media (max-width: 850px) {
            .info-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
            .hero {
                padding: 1.5rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">✦ Benchmark local com Ollama</div>
            <div class="hero-title">Piauí LLM Lab</div>
            <p class="hero-subtitle">
                Uma comparação leve e visual entre três modelos de linguagem
                executados localmente. Todos recebem as mesmas 10 questões sobre
                o Estado do Piauí e são avaliados pela mesma métrica: acurácia.
            </p>
        </div>

        <div class="info-grid">
            <div class="info-card">
                <div class="number">3</div>
                <div class="label">LLMs locais</div>
            </div>
            <div class="info-card">
                <div class="number">10</div>
                <div class="label">questões</div>
            </div>
            <div class="info-card">
                <div class="number">5</div>
                <div class="label">alternativas por questão</div>
            </div>
            <div class="info-card">
                <div class="number">30</div>
                <div class="label">inferências por execução</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def model_family_label(model: str) -> str:
    lower = model.lower()
    if "llama" in lower:
        return "Meta · Llama"
    if "qwen" in lower:
        return "Alibaba · Qwen"
    if "gemma" in lower:
        return "Google · Gemma"
    if "mistral" in lower:
        return "Mistral"
    return "Modelo local"


# ---------------------------------------------------------------------------
# Benchmark data
# ---------------------------------------------------------------------------

def load_benchmark() -> list[dict[str, str]]:
    required_columns = {
        "ID", "Categoria", "Pergunta", "A", "B", "C", "D", "E", "Gabarito", "Fonte"
    }

    if not BENCHMARK_FILE.exists():
        raise FileNotFoundError(
            f"Arquivo de benchmark não encontrado: {BENCHMARK_FILE}"
        )

    with BENCHMARK_FILE.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)

        if reader.fieldnames is None:
            raise ValueError("O CSV do benchmark não possui cabeçalho.")

        missing = required_columns - set(reader.fieldnames)
        if missing:
            raise ValueError(
                "O benchmark não contém as colunas obrigatórias: "
                + ", ".join(sorted(missing))
            )

        questions: list[dict[str, str]] = []
        ids_seen: set[str] = set()

        for row_number, row in enumerate(reader, start=2):
            normalized = {
                key: (value or "").strip()
                for key, value in row.items()
            }

            question_id = normalized["ID"]
            if not question_id:
                raise ValueError(f"ID vazio na linha {row_number}.")

            if question_id in ids_seen:
                raise ValueError(f"ID duplicado no benchmark: {question_id}.")
            ids_seen.add(question_id)

            if not normalized["Pergunta"]:
                raise ValueError(f"Pergunta vazia na linha {row_number}.")

            for letter in sorted(VALID_ANSWERS):
                if not normalized[letter]:
                    raise ValueError(
                        f"Alternativa {letter} vazia na questão {question_id}."
                    )

            answer = normalized["Gabarito"].upper()
            if answer not in VALID_ANSWERS:
                raise ValueError(
                    f"Gabarito inválido na questão {question_id}: {answer!r}."
                )

            normalized["Gabarito"] = answer
            questions.append(normalized)

    if len(questions) != 10:
        raise ValueError(
            "O benchmark deve possuir exatamente 10 questões; "
            f"foram encontradas {len(questions)}."
        )

    return questions


# ---------------------------------------------------------------------------
# Ollama client
# ---------------------------------------------------------------------------

def get_installed_models() -> list[str]:
    response = requests.get(
        f"{OLLAMA_BASE_URL}/api/tags",
        timeout=5,
    )
    response.raise_for_status()

    data = response.json()
    models: list[str] = []

    for item in data.get("models", []):
        name = item.get("name") or item.get("model")
        if name:
            models.append(str(name))

    return sorted(set(models))


def build_prompt(question: dict[str, str]) -> str:
    return (
        "Você está participando de um benchmark fechado de conhecimento factual "
        "sobre o Estado do Piauí.\n\n"
        "Analise a questão de múltipla escolha e selecione exatamente uma alternativa.\n"
        "Não use ferramentas, busca na web ou fontes externas.\n\n"
        f"PERGUNTA:\n{question['Pergunta']}\n\n"
        "ALTERNATIVAS:\n"
        f"A) {question['A']}\n"
        f"B) {question['B']}\n"
        f"C) {question['C']}\n"
        f"D) {question['D']}\n"
        f"E) {question['E']}\n\n"
        "Responda somente no formato JSON solicitado, escolhendo A, B, C, D ou E."
    )


def ask_model(
    model: str,
    question: dict[str, str],
) -> tuple[str | None, float, str | None]:
    payload: dict[str, Any] = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Responda às questões do benchmark de maneira objetiva. "
                    "Escolha uma única alternativa entre A, B, C, D e E."
                ),
            },
            {
                "role": "user",
                "content": build_prompt(question),
            },
        ],
        "stream": False,
        "format": ANSWER_SCHEMA,
        "think": False,
        "options": {
            "temperature": 0,
        },
    }

    started_at = time.perf_counter()

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            timeout=300,
        )
        response.raise_for_status()
        elapsed = time.perf_counter() - started_at

        data = response.json()
        content = data.get("message", {}).get("content", "")
        parsed = json.loads(content)

        answer = str(parsed.get("answer", "")).strip().upper()
        if answer not in VALID_ANSWERS:
            return None, elapsed, "Resposta fora do conjunto A–E."

        return answer, elapsed, None

    except requests.Timeout:
        return None, time.perf_counter() - started_at, "Tempo limite excedido."

    except requests.RequestException as exc:
        return (
            None,
            time.perf_counter() - started_at,
            f"Erro na API do Ollama: {exc}",
        )

    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        return (
            None,
            time.perf_counter() - started_at,
            f"Saída estruturada inválida: {exc}",
        )


# ---------------------------------------------------------------------------
# Benchmark execution and metrics
# ---------------------------------------------------------------------------

def run_benchmark(
    models: list[str],
    questions: list[dict[str, str]],
) -> list[dict[str, Any]]:
    total = len(models) * len(questions)
    completed = 0

    progress = st.progress(0.0)
    status = st.empty()

    results: list[dict[str, Any]] = []

    for model in models:
        for question in questions:
            status.markdown(
                f"**Executando `{model}`** · questão "
                f"{question['ID']} de {len(questions)}"
            )

            answer, elapsed, error = ask_model(model, question)
            correct = answer == question["Gabarito"]

            results.append(
                {
                    "Modelo": model,
                    "Questão": int(question["ID"]),
                    "Categoria": question["Categoria"],
                    "Resposta": answer if answer else "ERRO",
                    "Gabarito": question["Gabarito"],
                    "Correta": correct,
                    "Tempo (s)": round(elapsed, 2),
                    "Erro": error or "",
                }
            )

            completed += 1
            progress.progress(completed / total)

    status.empty()
    progress.empty()

    return results


def calculate_summary(
    results: list[dict[str, Any]],
    models: list[str],
) -> list[dict[str, Any]]:
    summary: list[dict[str, Any]] = []

    for model in models:
        model_rows = [row for row in results if row["Modelo"] == model]
        hits = sum(1 for row in model_rows if row["Correta"])
        errors = len(model_rows) - hits
        accuracy = (hits / len(model_rows) * 100) if model_rows else 0.0

        mean_time = (
            sum(float(row["Tempo (s)"]) for row in model_rows) / len(model_rows)
            if model_rows
            else 0.0
        )

        summary.append(
            {
                "Modelo": model,
                "Acertos": hits,
                "Erros": errors,
                "Total": len(model_rows),
                "Acurácia (%)": round(accuracy, 2),
                "Tempo médio (s)": round(mean_time, 2),
            }
        )

    return sorted(
        summary,
        key=lambda row: (-float(row["Acurácia (%)"]), row["Modelo"]),
    )


def calculate_top_categories(
    results: list[dict[str, Any]],
    models: list[str],
) -> list[dict[str, Any]]:
    category_summary: list[dict[str, Any]] = []

    for model in models:
        model_rows = [row for row in results if row["Modelo"] == model]
        categories: dict[str, dict[str, int]] = {}

        for row in model_rows:
            category = str(row["Categoria"])
            categories.setdefault(category, {"Acertos": 0, "Total": 0})
            categories[category]["Total"] += 1

            if row["Correta"]:
                categories[category]["Acertos"] += 1

        best_hits = max(
            (item["Acertos"] for item in categories.values()),
            default=0,
        )

        top_categories = []
        if best_hits > 0:
            for category, item in categories.items():
                if item["Acertos"] == best_hits:
                    total = item["Total"]
                    accuracy = (item["Acertos"] / total * 100) if total else 0.0
                    top_categories.append(
                        {
                            "Categoria": category,
                            "Acertos": item["Acertos"],
                            "Total": total,
                            "Percentual": round(accuracy, 2),
                        }
                    )

        category_summary.append(
            {
                "Modelo": model,
                "Categorias": sorted(
                    top_categories,
                    key=lambda row: (
                        -int(row["Acertos"]),
                        -float(row["Percentual"]),
                        str(row["Categoria"]),
                    ),
                ),
            }
        )

    return category_summary


def results_to_csv(results: list[dict[str, Any]]) -> bytes:
    output = io.StringIO()
    fieldnames = [
        "Modelo",
        "Questão",
        "Categoria",
        "Resposta",
        "Gabarito",
        "Correta",
        "Tempo (s)",
        "Erro",
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

    return output.getvalue().encode("utf-8-sig")


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------

def render_question(question: dict[str, str]) -> None:
    options = "".join(
        f"<div style='margin:.30rem 0;color:#5e5667;'>"
        f"<strong>{letter})</strong> {escape(question[letter])}</div>"
        for letter in ["A", "B", "C", "D", "E"]
    )

    st.markdown(
        f"""
        <div class="question-card">
            <div class="question-meta">
                <span class="tag">Questão {escape(question["ID"])}</span>
                <span class="tag">{escape(question["Categoria"])}</span>
            </div>
            <div style="font-weight:800;color:#403748;margin-bottom:.7rem;">
                {escape(question["Pergunta"])}
            </div>
            {options}
            <div style="margin-top:.75rem;color:#777080;font-size:.82rem;">
                Gabarito:
                <span class="answer-chip">{escape(question["Gabarito"])}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_podium(summary: list[dict[str, Any]]) -> None:
    columns = st.columns(3, gap="medium")

    medals = ["1º lugar", "2º lugar", "3º lugar"]

    for index, (column, item) in enumerate(zip(columns, summary)):
        accuracy = float(item["Acurácia (%)"])
        card_class = "podium-card winner" if index == 0 else "podium-card"

        with column:
            st.markdown(
                f"""
                <div class="{card_class}">
                    <div class="podium-rank">{medals[index]}</div>
                    <div class="podium-model">{escape(str(item["Modelo"]))}</div>
                    <div class="podium-score">{accuracy:.0f}%</div>
                    <div class="podium-caption">
                        {int(item["Acertos"])}/10 acertos ·
                        {float(item["Tempo médio (s)"]):.2f}s em média
                    </div>
                    <div class="soft-progress">
                        <span style="width:{max(0, min(100, accuracy)):.2f}%"></span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_top_categories(category_summary: list[dict[str, Any]]) -> None:
    columns = st.columns(len(category_summary), gap="medium")

    for column, item in zip(columns, category_summary):
        categories = item["Categorias"]

        if categories:
            category_rows = "".join(
                f"""
                <div class="category-chip">
                    <span class="category-name">{escape(str(category["Categoria"]))}</span>
                    <span class="category-score">
                        {int(category["Acertos"])}/{int(category["Total"])}
                        ({float(category["Percentual"]):.0f}%)
                    </span>
                </div>
                """
                for category in categories
            )
        else:
            category_rows = """
                <div class="muted" style="font-size:.88rem;">
                    Nenhuma categoria com acertos nesta rodada.
                </div>
            """

        with column:
            st.markdown(
                f"""
                <div class="category-card">
                    <div class="podium-rank">Categorias mais acertadas</div>
                    <div class="category-model">{escape(str(item["Modelo"]))}</div>
                    {category_rows}
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_results_table(results: list[dict[str, Any]]) -> None:
    display_results = []

    for row in results:
        display_results.append(
            {
                "Modelo": row["Modelo"],
                "Questão": row["Questão"],
                "Categoria": row["Categoria"],
                "Resposta": row["Resposta"],
                "Gabarito": row["Gabarito"],
                "Resultado": "✓ Correta" if row["Correta"] else "✕ Incorreta",
                "Tempo (s)": row["Tempo (s)"],
                "Erro": row["Erro"],
            }
        )

    st.dataframe(
        display_results,
        use_container_width=True,
        hide_index=True,
    )


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

def main() -> None:
    st.set_page_config(
        page_title="Piauí LLM Lab",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    inject_css()
    render_hero()

    try:
        questions = load_benchmark()
    except (FileNotFoundError, ValueError) as exc:
        st.error(f"Falha ao carregar o benchmark: {exc}")
        st.stop()

    # Sidebar: environment and model selection
    with st.sidebar:
        st.markdown("## ✦ Configuração")
        st.caption(
            "Escolha os três modelos locais que participarão da comparação."
        )

        try:
            installed_models = get_installed_models()
            st.markdown(
                f"""
                <div class="status-ok">
                    Ollama conectado · {len(installed_models)} modelo(s) encontrado(s)
                </div>
                """,
                unsafe_allow_html=True,
            )
        except requests.RequestException:
            st.error("Não foi possível conectar ao Ollama.")
            st.code(
                "ollama --version\nollama list",
                language="powershell",
            )
            st.stop()

        if not installed_models:
            st.warning("Nenhum modelo foi encontrado no Ollama.")
            st.code(
                "ollama pull llama3.2:3b\n"
                "ollama pull qwen3.5:4b\n"
                "ollama pull gemma3:4b",
                language="powershell",
            )
            st.stop()

        preferred_installed = [
            model for model in PREFERRED_MODELS
            if model in installed_models
        ]

        default_models = preferred_installed.copy()
        for model in installed_models:
            if len(default_models) >= 3:
                break
            if model not in default_models:
                default_models.append(model)

        selected_models = st.multiselect(
            "Modelos",
            options=installed_models,
            default=default_models[:3],
            max_selections=3,
            help="Selecione exatamente três modelos.",
        )

        if selected_models:
            st.caption("Selecionados")
            for model in selected_models:
                st.markdown(
                    f"""
                    <span class="model-pill">
                        {escape(model_family_label(model))} · {escape(model)}
                    </span>
                    """,
                    unsafe_allow_html=True,
                )

        st.divider()
        st.caption(
            "As fontes do CSV são usadas apenas para validar o gabarito e "
            "não são enviadas aos modelos."
        )

    tab_overview, tab_questions, tab_results = st.tabs(
        ["Visão geral", "Questões", "Resultados"]
    )

    with tab_overview:
        left, right = st.columns([1.45, 1], gap="large")

        with left:
            st.markdown(
                """
                <div class="section-card">
                    <div class="section-title">Como o teste funciona</div>
                    <div class="muted">
                        Cada LLM recebe as mesmas dez questões, uma por vez e sem
                        compartilhar histórico entre perguntas. A temperatura fica
                        em 0 e a saída é limitada a uma alternativa entre A e E.
                    </div>
                    <div class="formula-box">
                        <strong>Acurácia</strong> =
                        número de respostas corretas ÷ 10 × 100
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with right:
            st.markdown(
                """
                <div class="section-card">
                    <div class="section-title">Condições controladas</div>
                    <div class="muted">
                        ✓ mesmo benchmark<br>
                        ✓ mesmo prompt<br>
                        ✓ mesma temperatura<br>
                        ✓ sem consulta à web<br>
                        ✓ 30 inferências por rodada
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("### Modelos da rodada")

        if len(selected_models) == 3:
            model_columns = st.columns(3, gap="medium")
            for column, model in zip(model_columns, selected_models):
                with column:
                    st.markdown(
                        f"""
                        <div class="section-card">
                            <div class="section-title">
                                {escape(model_family_label(model))}
                            </div>
                            <div style="font-weight:800;color:#4a4054;">
                                {escape(model)}
                            </div>
                            <div class="muted" style="font-size:.84rem;margin-top:.35rem;">
                                execução local via Ollama
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        else:
            st.info("Selecione exatamente três modelos na barra lateral.")

        st.markdown("### Executar")

        if len(selected_models) != 3:
            st.warning("Selecione exatamente três modelos antes de iniciar.")
        else:
            if st.button(
                "✦ Executar benchmark",
                type="primary",
                use_container_width=True,
            ):
                # Avoid displaying results from a previous model selection.
                st.session_state["results"] = run_benchmark(
                    selected_models,
                    questions,
                )
                st.session_state["models"] = selected_models.copy()
                st.success(
                    "Benchmark concluído. Abra a aba “Resultados” para ver a comparação."
                )

    with tab_questions:
        st.markdown("### As 10 questões")
        st.caption(
            "O gabarito aparece aqui para conferência humana. "
            "Ele não é incluído no prompt enviado aos modelos."
        )

        for question in questions:
            render_question(question)

    with tab_results:
        if "results" not in st.session_state:
            st.markdown(
                """
                <div class="section-card">
                    <div class="section-title">Nenhum resultado ainda</div>
                    <div class="muted">
                        Selecione três modelos e execute o benchmark na aba
                        <strong>Visão geral</strong>.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            results = st.session_state["results"]
            models_used = st.session_state["models"]
            summary = calculate_summary(results, models_used)
            top_categories = calculate_top_categories(results, models_used)

            st.markdown("### Comparação final")
            render_podium(summary)

            st.markdown("### Ranking")
            st.dataframe(
                summary,
                use_container_width=True,
                hide_index=True,
            )

            st.markdown("### Categorias mais acertadas")
            render_top_categories(top_categories)

            st.markdown("### Respostas por questão")
            render_results_table(results)

            st.caption(
                "O tempo médio é mostrado como informação auxiliar. "
                "A métrica principal exigida pela atividade é a acurácia."
            )

            st.download_button(
                "Baixar resultados em CSV",
                data=results_to_csv(results),
                file_name="resultados_benchmark_piaui.csv",
                mime="text/csv",
                use_container_width=True,
            )

    st.markdown(
        """
        <div class="footer-note">
            Piauí LLM Lab · benchmark educacional com inferência local via Ollama
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
