#!/usr/bin/env python3
"""Unified isometric 3D & CSS-animated SVG dashboard generator for Samuel Márquez Ruiz.

Generates dark/light and EN/ES SVGs in `assets/` using only the Python standard library.
Pass `--fetch-github` (or set FETCH_GITHUB=1) to refresh live repository telemetry.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
GITHUB_USER = "SamuelMarquezRuiz"

COS30 = 0.8660254037844387
SIN30 = 0.5

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "canvas": "#070B14",
        "card": "#0E1525",
        "elevated": "#151F35",
        "bezel": "#050810",
        "grid": "#162238",
        "border": "#23324D",
        "border_soft": "#1A253B",
        "text": "#F1F5F9",
        "secondary": "#94A3B8",
        "muted": "#64748B",
        "cyan": "#38BDF8",
        "cyan_top": "#7DD3FC",
        "cyan_left": "#0284C7",
        "cyan_right": "#075985",
        "cyan_soft": "#0A253C",
        "amber": "#F59E0B",
        "amber_top": "#FCD34D",
        "amber_left": "#D97706",
        "amber_right": "#92400E",
        "amber_soft": "#332005",
        "emerald": "#10B981",
        "emerald_top": "#6EE7B7",
        "emerald_left": "#059669",
        "emerald_right": "#065F46",
        "emerald_soft": "#072B21",
        "violet": "#A78BFA",
        "violet_top": "#DDD6FE",
        "violet_left": "#7C3AED",
        "violet_right": "#4C1D95",
        "violet_soft": "#221840",
        "rose": "#FB7185",
        "edge": "#334155",
        "shadow_opacity": "0.42",
        "glow_opacity": "0.16",
        "chip_bg": "#111B30",
        "chip_lip": "#080D18",
        "viewport": "#060A13",
    },
    "light": {
        "canvas": "#F8FAFC",
        "card": "#FFFFFF",
        "elevated": "#F1F5F9",
        "bezel": "#CBD5E1",
        "grid": "#E2E8F0",
        "border": "#CBD5E1",
        "border_soft": "#E2E8F0",
        "text": "#0F172A",
        "secondary": "#334155",
        "muted": "#64748B",
        "cyan": "#0284C7",
        "cyan_top": "#38BDF8",
        "cyan_left": "#0284C7",
        "cyan_right": "#0369A1",
        "cyan_soft": "#E0F2FE",
        "amber": "#D97706",
        "amber_top": "#FBBF24",
        "amber_left": "#D97706",
        "amber_right": "#B45309",
        "amber_soft": "#FEF3C7",
        "emerald": "#059669",
        "emerald_top": "#34D399",
        "emerald_left": "#059669",
        "emerald_right": "#047857",
        "emerald_soft": "#D1FAE5",
        "violet": "#7C3AED",
        "violet_top": "#A78BFA",
        "violet_left": "#7C3AED",
        "violet_right": "#5B21B6",
        "violet_soft": "#EDE9FE",
        "rose": "#BE123C",
        "edge": "#94A3B8",
        "shadow_opacity": "0.16",
        "glow_opacity": "0.11",
        "chip_bg": "#F8FAFC",
        "chip_lip": "#CBD5E1",
        "viewport": "#EFF4FA",
    },
}

DEFAULT_TELEMETRY: dict[str, Any] = {
    "mode": "SNAPSHOT",
    "repos": 12,
    "stars": 14,
    "updated": "2026-12-03",
    "languages": [
        ("Python", 32, "cyan"),
        ("TypeScript", 25, "violet"),
        ("Java / Groovy", 20, "amber"),
        ("Kotlin", 14, "emerald"),
        ("SQL", 9, "cyan"),
    ],
}

COPY: dict[str, dict[str, Any]] = {
    "en": {
        "suffix": "",
        "avail": "OPEN TO WORK · EU / REMOTE",
        "avail_w": 206,
        "hero_eyebrow": "// DATA · AI · QA SYSTEMS",
        "hero_sub": "Data Engineering, AI & Event-Driven QA",
        "hero_sub_size": "15.5",
        "hero_bio1": "Building analytical pipelines, multiplatform apps, and automated",
        "hero_bio2": "Kafka + Karate verification suites from Málaga, Spain.",
        "hero_chips": [
            ("REWE DIGITAL", "Cologne · IO QA", "amber"),
            ("UMA INTERN", "Data Analyst", "cyan"),
            ("AI & BIG DATA", "Grado E · 26–27", "emerald"),
        ],
        "hero_cmd": '$ status --loc="Málaga, ES" --langs="ES / EN (B2–C1)"',
        "hero_alt": "Isometric 3D distributed systems architecture header for Samuel Márquez Ruiz",
        "iso_nodes": {
            "data": "DATA & AI",
            "apps": "APPS & UI",
            "qa": "QA VERIFIER",
            "kafka": "KAFKA BUS",
        },
        "exp_header": "EXPERIENCE // CAREER & ACADEMIC TRACK",
        "exp_sub": "2024 → 2027 · 4 MILESTONES",
        "exp_alt": "Career and academic milestone dashboard from 2024 to 2027",
        "exp_cards": [
            (
                "01 · SOFTWARE / QA",
                "FEB–MAY 2026",
                "amber",
                False,
                "REWE Digital — IO Team · Cologne",
                "Dual VET / Erasmus backend & QA automation across online,",
                "Click & Collect & delivery flows (Kafka · Karate · Java).",
            ),
            (
                "02 · DATA ANALYST",
                "APR–MAY 2025",
                "cyan",
                False,
                "University of Málaga (UMA) · Spain",
                "Cleaned and analyzed large datasets with Python (Pandas,",
                "NumPy), SQL & Excel, automating routine EDA workflows.",
            ),
            (
                "03 · SPECIALIZATION",
                "2026–2027 · ACTIVE",
                "emerald",
                True,
                "AI & Big Data (Grado E)",
                "Extending engineering foundations into analytical pipelines,",
                "machine learning workflows & large-scale data systems.",
            ),
            (
                "04 · CORE DEGREE",
                "2024–2026",
                "violet",
                False,
                "DAM · CPIFP Alan Turing (Málaga)",
                "Multiplatform architecture across mobile (Kotlin), web",
                "(Angular), relational databases & backend REST services.",
            ),
        ],
        "stack_header": "ARCHITECTURE // INTERCONNECTED STACK",
        "stack_sub": "4 DOMAINS → CENTRAL SYSTEM CORE",
        "stack_core": "CORE",
        "stack_alt": "Categorized bento tech stack connected to an isometric system core",
        "stack_domains": [
            ("01 · DATA & AI", "cyan", ["Python", "Pandas", "NumPy", "Matplotlib", "Seaborn", "Streamlit", "SQL", "Excel", "Power BI"]),
            ("02 · BACKEND & STREAMS", "amber", ["Apache Kafka", "Java", "Groovy", "Node.js", "Express", "Prisma"]),
            ("03 · FRONTEND & MOBILE", "violet", ["Angular", "TypeScript", "Kotlin", "Jetpack Compose", "C# / WPF"]),
            ("04 · QA, DB & DEVOPS", "emerald", ["Karate Framework", "PostgreSQL", "SQLite", "Supabase", "Docker", "GitHub Actions", "Vercel", "Git", "Linux / macOS"]),
        ],
        "bm_tag": "SINK_01 // MULTIPLATFORM + BI",
        "bm_cta": "VIEW REPO ↗",
        "bm_desc": "Book exchange & analytics platform across mobile, web & BI.",
        "bm_layers": [
            ("CLIENT", "Kotlin · Angular", "violet"),
            ("API", "Node · Prisma", "amber"),
            ("STORE", "PostgreSQL", "emerald"),
            ("BI", "Power BI", "cyan"),
        ],
        "bm_tags": ["Kotlin", "Angular", "Node.js", "Prisma", "PostgreSQL", "Power BI"],
        "bm_alt": "BookMatch pseudo-3D project card with 4-tier isometric stack",
        "seis_tag": "SINK_02 // GEOSPATIAL TELEMETRY",
        "seis_cta": "VIEW REPO ↗",
        "seis_title": "Global Seismic Monitor",
        "seis_desc": "Angular telemetry UI with Tectonic Dark & open-source map layers.",
        "seis_hud": "TECTONIC_DARK · OSM",
        "seis_live": "LIVE",
        "seis_tags": ["Angular", "TypeScript", "Tectonic Dark UI", "OSM Layers"],
        "seis_alt": "Global Seismic Monitor pseudo-3D project card with isometric tectonic grid",
        "and_tag": "SINK_01B // ANDROID CLIENT",
        "and_title": "BookMatch Android",
        "and_desc": "Native Kotlin & Jetpack Compose mobile client.",
        "and_cta": "VIEW ANDROID REPO ↗",
        "and_alt": "BookMatch Android native Kotlin companion repository card",
        "tel_header": "TELEMETRY // LIVE RUNTIME & ACTIVITY",
        "tel_sub": "GITHUB ACTIONS · DAILY SYNC",
        "tel_title": "samuel@malaga:~/telemetry — zsh",
        "tel_online": "ONLINE",
        "tel_rows": [
            ("TARGET", "Data Analyst · Data Eng · Fullstack / QA", "cyan"),
            ("PIPES", "Python · Pandas · SQL · Power BI · Streamlit", "emerald"),
            ("QA_RUN", "Apache Kafka · Karate Framework · Java/Groovy", "amber"),
            ("TRACK", "AI & Big Data (Grado E · 2026–2027)", "violet"),
            ("SYNC", "Automated daily asset rebuild via Actions", "cyan"),
        ],
        "tel_cmd": "$ watch --source=github-actions --sync=daily",
        "tel_right": "RUNTIME TELEMETRY // STACK SHARE",
        "tel_repos": "REPOS",
        "tel_stars": "STARS",
        "tel_sync": "SYNC",
        "tel_mode_snapshot": "SNAPSHOT",
        "tel_mode_live": "LIVE SYNC",
        "tel_alt": "Live engineering telemetry terminal and runtime stack distribution",
        "btn_cv_title": "Download CV",
        "btn_cv_sub": "./docs/CV.pdf",
        "btn_mail_title": "Send Email",
        "btn_mail_sub": "samuelmarquez588",
    },
    "es": {
        "suffix": "-es",
        "avail": "DISPONIBLE · UE / REMOTO",
        "avail_w": 196,
        "hero_eyebrow": "// DATOS · IA · SISTEMAS QA",
        "hero_sub": "Ingeniería de Datos, IA y QA Dirigido por Eventos",
        "hero_sub_size": "14.5",
        "hero_bio1": "Pipelines analíticos, apps multiplataforma y suites automatizadas",
        "hero_bio2": "sobre Kafka y Karate desde Málaga, España.",
        "hero_chips": [
            ("REWE DIGITAL", "Colonia · IO QA", "amber"),
            ("UMA PRÁCTICAS", "Data Analyst", "cyan"),
            ("IA Y BIG DATA", "Grado E · 26–27", "emerald"),
        ],
        "hero_cmd": '$ status --loc="Málaga, ES" --langs="ES / EN (B2–C1)"',
        "hero_alt": "Cabecera isométrica 3D de sistemas distribuidos para Samuel Márquez Ruiz",
        "iso_nodes": {
            "data": "DATA E IA",
            "apps": "APPS Y UI",
            "qa": "QA & KARATE",
            "kafka": "BUS KAFKA",
        },
        "exp_header": "EXPERIENCIA // TRAYECTORIA Y FORMACIÓN",
        "exp_sub": "2024 → 2027 · 4 HITOS",
        "exp_alt": "Panel de trayectoria profesional y académica de 2024 a 2027",
        "exp_cards": [
            (
                "01 · SOFTWARE / QA",
                "FEB–MAY 2026",
                "amber",
                False,
                "REWE Digital — Equipo IO · Colonia",
                "FP Dual / Erasmus en backend y automatización QA para",
                "pedidos online, Click & Collect y entrega (Kafka · Karate).",
            ),
            (
                "02 · DATA ANALYST",
                "ABR–MAY 2025",
                "cyan",
                False,
                "Universidad de Málaga (UMA) · España",
                "Limpieza y análisis de datasets con Python (Pandas, NumPy),",
                "SQL y Excel, automatizando flujos exploratorios (EDA).",
            ),
            (
                "03 · ESPECIALIZACIÓN",
                "2026–2027 · ACTIVO",
                "emerald",
                True,
                "IA y Big Data (Grado E)",
                "Ampliando la base de ingeniería hacia pipelines analíticos,",
                "flujos de machine learning y datos a gran escala.",
            ),
            (
                "04 · TITULACIÓN BASE",
                "2024–2026",
                "violet",
                False,
                "DAM · CPIFP Alan Turing (Málaga)",
                "Arquitectura multiplataforma en móvil (Kotlin), web",
                "(Angular), bases de datos relacionales y APIs REST.",
            ),
        ],
        "stack_header": "ARQUITECTURA // STACK INTERCONECTADO",
        "stack_sub": "4 DOMINIOS → NÚCLEO DE SISTEMA",
        "stack_core": "NÚCLEO",
        "stack_alt": "Bento de stack técnico conectado a un núcleo isométrico 3D",
        "stack_domains": [
            ("01 · DATA E IA", "cyan", ["Python", "Pandas", "NumPy", "Matplotlib", "Seaborn", "Streamlit", "SQL", "Excel", "Power BI"]),
            ("02 · BACKEND Y STREAMS", "amber", ["Apache Kafka", "Java", "Groovy", "Node.js", "Express", "Prisma"]),
            ("03 · FRONTEND Y MÓVIL", "violet", ["Angular", "TypeScript", "Kotlin", "Jetpack Compose", "C# / WPF"]),
            ("04 · QA, BD Y DEVOPS", "emerald", ["Karate Framework", "PostgreSQL", "SQLite", "Supabase", "Docker", "GitHub Actions", "Vercel", "Git", "Linux / macOS"]),
        ],
        "bm_tag": "SINK_01 // MULTIPLATAFORMA + BI",
        "bm_cta": "VER REPO ↗",
        "bm_desc": "Plataforma de libros en móvil, web, API y analítica Power BI.",
        "bm_layers": [
            ("CLIENTE", "Kotlin · Angular", "violet"),
            ("API", "Node · Prisma", "amber"),
            ("DATOS", "PostgreSQL", "emerald"),
            ("BI", "Power BI", "cyan"),
        ],
        "bm_tags": ["Kotlin", "Angular", "Node.js", "Prisma", "PostgreSQL", "Power BI"],
        "bm_alt": "Tarjeta pseudo-3D de BookMatch con pila isométrica de 4 capas",
        "seis_tag": "SINK_02 // TELEMETRÍA GEOESPACIAL",
        "seis_cta": "VER REPO ↗",
        "seis_title": "Global Seismic Monitor",
        "seis_desc": "Telemetría sísmica en Angular con interfaz Tectonic Dark y OSM.",
        "seis_hud": "TECTONIC_DARK · OSM",
        "seis_live": "EN VIVO",
        "seis_tags": ["Angular", "TypeScript", "Tectonic Dark UI", "Capas OSM"],
        "seis_alt": "Tarjeta pseudo-3D de Global Seismic Monitor con malla tectónica isométrica",
        "and_tag": "SINK_01B // CLIENTE ANDROID",
        "and_title": "BookMatch Android",
        "and_desc": "App nativa en Kotlin y Jetpack Compose para BookMatch.",
        "and_cta": "VER REPO ANDROID ↗",
        "and_alt": "Tarjeta compañera del repositorio nativo BookMatch Android en Kotlin",
        "tel_header": "TELEMETRÍA // RUNTIME Y ACTIVIDAD EN VIVO",
        "tel_sub": "GITHUB ACTIONS · SYNC DIARIO",
        "tel_title": "samuel@malaga:~/telemetry — zsh",
        "tel_online": "ACTIVO",
        "tel_rows": [
            ("PERFIL", "Data Analyst · Data Eng · Fullstack / QA", "cyan"),
            ("PIPES", "Python · Pandas · SQL · Power BI · Streamlit", "emerald"),
            ("QA_RUN", "Apache Kafka · Karate Framework · Java/Groovy", "amber"),
            ("RUTA", "IA y Big Data (Grado E · 2026–2027)", "violet"),
            ("SYNC", "Actualización diaria automatizada vía Actions", "cyan"),
        ],
        "tel_cmd": "$ watch --source=github-actions --sync=daily",
        "tel_right": "TELEMETRÍA RUNTIME // DISTRIBUCIÓN",
        "tel_repos": "REPOS",
        "tel_stars": "ESTRELLAS",
        "tel_sync": "SYNC",
        "tel_mode_snapshot": "SNAPSHOT",
        "tel_mode_live": "LIVE SYNC",
        "tel_alt": "Terminal de telemetría en vivo y distribución de stack",
        "btn_cv_title": "Descargar CV",
        "btn_cv_sub": "./docs/CV.pdf",
        "btn_mail_title": "Enviar Email",
        "btn_mail_sub": "samuelmarquez588",
    },
}

FONT_SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


def esc(val: str) -> str:
    return html.escape(val, quote=True)


def fetch_github_telemetry() -> dict[str, Any]:
    """Fetch public profile and language distribution from GitHub REST API."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{GITHUB_USER}-profile-generator",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        req_user = urllib.request.Request(f"https://api.github.com/users/{GITHUB_USER}", headers=headers)
        with urllib.request.urlopen(req_user, timeout=10) as resp:
            user_data = json.loads(resp.read().decode("utf-8"))

        req_repos = urllib.request.Request(
            f"https://api.github.com/users/{GITHUB_USER}/repos?per_page=100&type=owner",
            headers=headers,
        )
        with urllib.request.urlopen(req_repos, timeout=10) as resp:
            repos_data = json.loads(resp.read().decode("utf-8"))

        stars = sum(int(r.get("stargazers_count", 0)) for r in repos_data)
        lang_counts: dict[str, int] = {}
        for r in repos_data:
            lang = r.get("language")
            if lang:
                lang_counts[lang] = lang_counts.get(lang, 0) + max(1, int(r.get("size", 1)))

        palette_cycle = ["cyan", "violet", "amber", "emerald", "cyan"]
        total = sum(lang_counts.values()) or 1
        top_langs: list[tuple[str, int, str]] = []
        for idx, (lang, weight) in enumerate(sorted(lang_counts.items(), key=lambda kv: kv[1], reverse=True)[:5]):
            pct = max(4, round(weight * 100 / total))
            top_langs.append((lang, pct, palette_cycle[idx % len(palette_cycle)]))

        if not top_langs:
            top_langs = DEFAULT_TELEMETRY["languages"]

        return {
            "mode": "LIVE SYNC",
            "repos": int(user_data.get("public_repos", len(repos_data))),
            "stars": stars,
            "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
            "languages": top_langs,
        }
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError):
        return dict(DEFAULT_TELEMETRY)


def shared_styles() -> str:
    return """  <style><![CDATA[
    @keyframes floatA {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-5px); }
    }
    @keyframes floatB {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-4px); }
    }
    @keyframes floatC {
      0%, 100% { transform: translateY(-2px); }
      50% { transform: translateY(3px); }
    }
    @keyframes floatD {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-6px); }
    }
    @keyframes shadowPulse {
      0%, 100% { opacity: 0.42; }
      50% { opacity: 0.22; }
    }
    @keyframes conduitFlow {
      from { stroke-dashoffset: 100; }
      to { stroke-dashoffset: 0; }
    }
    @keyframes ledPulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.32; }
    }
    @keyframes cursorBlink {
      0%, 49% { opacity: 1; }
      50%, 100% { opacity: 0; }
    }
    @keyframes barPulse {
      0%, 100% { transform: scaleY(0.55); }
      50% { transform: scaleY(1); }
    }
    @keyframes rippleRing {
      0% { transform: scale(0.35); opacity: 0.85; }
      100% { transform: scale(2.1); opacity: 0; }
    }
    @keyframes sheenSweep {
      0% { transform: translateX(-120px); }
      60%, 100% { transform: translateX(360px); }
    }
    .float-a { animation: floatA 4.6s ease-in-out infinite; }
    .float-b { animation: floatB 5.2s ease-in-out infinite; animation-delay: 0.6s; }
    .float-c { animation: floatC 4.8s ease-in-out infinite; animation-delay: 1.1s; }
    .float-d { animation: floatD 5.6s ease-in-out infinite; animation-delay: 0.3s; }
    .shadow-pulse { animation: shadowPulse 4.6s ease-in-out infinite; }
    .conduit-pulse { animation: conduitFlow 2.6s linear infinite; }
    .conduit-pulse-slow { animation: conduitFlow 3.4s linear infinite; }
    .led-pulse { animation: ledPulse 2.2s ease-in-out infinite; }
    .led-fast { animation: ledPulse 1.3s ease-in-out infinite; }
    .cursor-blink { animation: cursorBlink 1.05s step-end infinite; }
    .bar-pulse {
      transform-box: fill-box;
      transform-origin: 50% 100%;
      animation: barPulse 2.1s ease-in-out infinite;
    }
    .ripple-ring {
      transform-box: fill-box;
      transform-origin: center;
      animation: rippleRing 2.6s ease-out infinite;
    }
    .ripple-ring-delay {
      transform-box: fill-box;
      transform-origin: center;
      animation: rippleRing 2.6s ease-out infinite;
      animation-delay: 1.3s;
    }
    .sheen-sweep { animation: sheenSweep 5.2s ease-in-out infinite; }
    @media (prefers-reduced-motion: reduce) {
      .float-a, .float-b, .float-c, .float-d, .shadow-pulse,
      .conduit-pulse, .conduit-pulse-slow, .led-pulse, .led-fast,
      .cursor-blink, .bar-pulse, .ripple-ring, .ripple-ring-delay,
      .sheen-sweep {
        animation: none !important;
      }
    }
  ]]></style>"""


def svg_wrap(w: int, h: int, body: str, desc: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(desc)}">\n'
        f"  <title>{esc(desc)}</title>\n"
        f"{shared_styles()}\n"
        f"{body}\n"
        f"</svg>\n"
    )


def frame_shell(
    w: int,
    h: int,
    uid: str,
    t: dict[str, str],
    header_left: str,
    header_right: str,
    accent_key: str,
    extra_defs: str = "",
) -> list[str]:
    """Emit the unified outer container, background grid, radial glow, and top header bar."""
    accent = t[accent_key]
    return [
        "  <defs>",
        f'    <clipPath id="{uid}-clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13"/></clipPath>',
        f'    <pattern id="{uid}-grid" width="24" height="24" patternUnits="userSpaceOnUse">',
        f'      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid"]}" stroke-width="0.7"/>',
        "    </pattern>",
        f'    <radialGradient id="{uid}-glow" cx="50%" cy="55%" r="55%">',
        f'      <stop offset="0%" stop-color="{accent}" stop-opacity="{t["glow_opacity"]}"/>',
        f'      <stop offset="100%" stop-color="{t["canvas"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        extra_defs,
        "  </defs>",
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["canvas"]}" stroke="{t["border"]}"/>',
        f'  <g clip-path="url(#{uid}-clip)">',
        f'    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#{uid}-grid)"/>',
        f'    <ellipse cx="{w / 2:.0f}" cy="{h * 0.56:.0f}" rx="{w * 0.42:.0f}" ry="{h * 0.45:.0f}" fill="url(#{uid}-glow)"/>',
        f'    <rect x="1" y="1" width="{w - 2}" height="38" fill="{t["elevated"]}"/>',
        f'    <line x1="1" y1="39" x2="{w - 1}" y2="39" stroke="{t["border"]}"/>',
        "  </g>",
        f'  <circle cx="20" cy="20" r="3.6" fill="{accent}" class="led-pulse"/>',
        f'  <text x="34" y="23.5" font-family="{FONT_MONO}" font-size="10.8" font-weight="700" fill="{accent}">{esc(header_left)}</text>',
        f'  <text x="{w - 20}" y="23.5" text-anchor="end" font-family="{FONT_MONO}" font-size="10" font-weight="500" fill="{t["muted"]}">{esc(header_right)}</text>',
    ]


def iso_project(u: float, v: float, z: float, ox: float, oy: float, scale: float) -> tuple[float, float]:
    x = ox + (u - v) * COS30 * scale
    y = oy + (u + v) * SIN30 * scale - z * scale
    return x, y


def pts_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def iso_shadow(
    u: float,
    v: float,
    du: float,
    dv: float,
    ox: float,
    oy: float,
    scale: float,
    opacity: str = "0.35",
) -> str:
    p0 = iso_project(u, v, 0.0, ox, oy, scale)
    p1 = iso_project(u + du, v, 0.0, ox, oy, scale)
    p2 = iso_project(u + du, v + dv, 0.0, ox, oy, scale)
    p3 = iso_project(u, v + dv, 0.0, ox, oy, scale)
    return f'  <polygon points="{pts_str([p0, p1, p2, p3])}" fill="#000000" opacity="{opacity}" class="shadow-pulse"/>'


def iso_prism(
    u: float,
    v: float,
    z: float,
    du: float,
    dv: float,
    dz: float,
    top_c: str,
    left_c: str,
    right_c: str,
    stroke: str,
    ox: float,
    oy: float,
    scale: float,
) -> str:
    t0 = iso_project(u, v, z + dz, ox, oy, scale)
    t1 = iso_project(u + du, v, z + dz, ox, oy, scale)
    t2 = iso_project(u + du, v + dv, z + dz, ox, oy, scale)
    t3 = iso_project(u, v + dv, z + dz, ox, oy, scale)

    b1 = iso_project(u + du, v, z, ox, oy, scale)
    b2 = iso_project(u + du, v + dv, z, ox, oy, scale)
    b3 = iso_project(u, v + dv, z, ox, oy, scale)

    return "\n".join([
        f'  <polygon points="{pts_str([t3, t2, b2, b3])}" fill="{left_c}" stroke="{stroke}" stroke-width="0.9" stroke-linejoin="round"/>',
        f'  <polygon points="{pts_str([t1, t2, b2, b1])}" fill="{right_c}" stroke="{stroke}" stroke-width="0.9" stroke-linejoin="round"/>',
        f'  <polygon points="{pts_str([t0, t1, t2, t3])}" fill="{top_c}" stroke="{stroke}" stroke-width="0.9" stroke-linejoin="round"/>',
        f'  <polyline points="{pts_str([t3, t2, t1])}" fill="none" stroke="#FFFFFF" stroke-width="1.0" opacity="0.55" stroke-linecap="round" stroke-linejoin="round"/>',
    ])


def iso_conduit(
    pts_3d: list[tuple[float, float, float]],
    base_color: str,
    pulse_color: str,
    ox: float,
    oy: float,
    scale: float,
    delay: float = 0.0,
) -> str:
    proj = [iso_project(u, v, z, ox, oy, scale) for u, v, z in pts_3d]
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in proj)
    return "\n".join([
        f'  <path d="{d}" fill="none" stroke="{base_color}" stroke-width="1.5" stroke-dasharray="3 3" opacity="0.65"/>',
        f'  <path d="{d}" fill="none" stroke="{pulse_color}" stroke-width="2.6" stroke-linecap="round" pathLength="100" stroke-dasharray="16 84" class="conduit-pulse" style="animation-delay:{delay:.2f}s"/>',
    ])


def render_hero(t: dict[str, str], copy: dict[str, Any]) -> str:
    w, h = 880, 380
    ox, oy, scale = 656.0, 114.0, 22.0
    avail_w = copy["avail_w"]
    cmd = copy["hero_cmd"]
    cursor_x = 30 + len(cmd) * 6.45 + 6

    parts = [
        "  <defs>",
        f'    <clipPath id="hero-clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13"/></clipPath>',
        f'    <clipPath id="avail-clip"><rect x="30" y="28" width="{avail_w}" height="24" rx="12"/></clipPath>',
        '    <pattern id="hero-grid" width="24" height="24" patternUnits="userSpaceOnUse">',
        f'      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid"]}" stroke-width="0.7"/>',
        "    </pattern>",
        '    <linearGradient id="hero-bar" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="{t["cyan"]}"/>',
        f'      <stop offset="50%" stop-color="{t["emerald"]}"/>',
        f'      <stop offset="100%" stop-color="{t["violet"]}"/>',
        "    </linearGradient>",
        '    <linearGradient id="sheen-grad" x1="0%" y1="0%" x2="100%" y2="0%">',
        '      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>',
        '      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.24"/>',
        '      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>',
        "    </linearGradient>",
        '    <radialGradient id="stage-glow" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="{t["glow_opacity"]}"/>',
        f'      <stop offset="55%" stop-color="{t["violet"]}" stop-opacity="0.08"/>',
        f'      <stop offset="100%" stop-color="{t["canvas"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <filter id="card-shadow" x="-8%" y="-8%" width="116%" height="122%">',
        f'      <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000000" flood-opacity="{t["shadow_opacity"]}"/>',
        "    </filter>",
        "  </defs>",
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["canvas"]}" stroke="{t["border"]}"/>',
        '  <g clip-path="url(#hero-clip)">',
        f'    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#hero-grid)"/>',
        '    <circle cx="656" cy="195" r="220" fill="url(#stage-glow)"/>',
        "  </g>",
        f'  <rect x="30" y="28" width="{avail_w}" height="24" rx="12" fill="{t["emerald_soft"]}" stroke="{t["emerald"]}" stroke-width="1"/>',
        '  <g clip-path="url(#avail-clip)">',
        '    <rect x="0" y="28" width="52" height="24" fill="url(#sheen-grad)" class="sheen-sweep"/>',
        "  </g>",
        f'  <circle cx="44" cy="40" r="3.8" fill="{t["emerald"]}" class="led-fast"/>',
        f'  <circle cx="44" cy="40" r="3.8" fill="none" stroke="{t["emerald"]}" stroke-width="1.2" class="ripple-ring"/>',
        f'  <text x="56" y="43.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["emerald"]}">{esc(copy["avail"])}</text>',
        f'  <text x="30" y="80" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["cyan"]}">{esc(copy["hero_eyebrow"])}</text>',
        f'  <text x="30" y="116" font-family="{FONT_SANS}" font-size="30" font-weight="800" fill="{t["text"]}" letter-spacing="-0.03em">Samuel Márquez Ruiz</text>',
        f'  <rect x="30" y="128" width="196" height="3" rx="1.5" fill="url(#hero-bar)"/>',
        f'  <text x="30" y="156" font-family="{FONT_SANS}" font-size="{copy["hero_sub_size"]}" font-weight="600" fill="{t["text"]}">{esc(copy["hero_sub"])}</text>',
        f'  <text x="30" y="184" font-family="{FONT_SANS}" font-size="12.2" fill="{t["secondary"]}">{esc(copy["hero_bio1"])}</text>',
        f'  <text x="30" y="203" font-family="{FONT_SANS}" font-size="12.2" fill="{t["secondary"]}">{esc(copy["hero_bio2"])}</text>',
    ]

    for cx, (ctop, cbot, ckey) in zip([30, 166, 302], copy["hero_chips"]):
        col = t[ckey]
        parts.extend([
            f'  <rect x="{cx}" y="232" width="126" height="48" rx="9" fill="{t["chip_lip"]}"/>',
            f'  <rect x="{cx}" y="229" width="126" height="46" rx="9" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>',
            f'  <rect x="{cx}" y="229" width="126" height="3" rx="1.5" fill="{col}"/>',
            f'  <text x="{cx + 12}" y="249" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{col}">{esc(ctop)}</text>',
            f'  <text x="{cx + 12}" y="265" font-family="{FONT_SANS}" font-size="11.2" font-weight="600" fill="{t["text"]}">{esc(cbot)}</text>',
        ])

    parts.extend([
        f'  <line x1="30" y1="312" x2="432" y2="312" stroke="{t["border_soft"]}"/>',
        f'  <text x="30" y="338" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{t["emerald"]}">{esc(cmd)}</text>',
        f'  <rect x="{cursor_x:.1f}" y="328" width="6.5" height="12" rx="1" fill="{t["cyan"]}" class="cursor-blink"/>',
        f'  <rect x="454" y="24" width="402" height="332" rx="14" fill="{t["card"]}" stroke="{t["border"]}" filter="url(#card-shadow)"/>',
    ])

    for step in range(7):
        p_a = iso_project(step, 0.0, 0.0, ox, oy, scale)
        p_b = iso_project(step, 6.0, 0.0, ox, oy, scale)
        p_c = iso_project(0.0, step, 0.0, ox, oy, scale)
        p_d = iso_project(6.0, step, 0.0, ox, oy, scale)
        parts.append(f'  <line x1="{p_a[0]:.1f}" y1="{p_a[1]:.1f}" x2="{p_b[0]:.1f}" y2="{p_b[1]:.1f}" stroke="{t["grid"]}" stroke-width="0.9"/>')
        parts.append(f'  <line x1="{p_c[0]:.1f}" y1="{p_c[1]:.1f}" x2="{p_d[0]:.1f}" y2="{p_d[1]:.1f}" stroke="{t["grid"]}" stroke-width="0.9"/>')

    parts.extend([
        iso_shadow(0.35, 0.35, 1.4, 1.4, ox, oy, scale, opacity=t["shadow_opacity"]),
        iso_shadow(0.35, 4.35, 1.4, 1.4, ox, oy, scale, opacity=t["shadow_opacity"]),
        iso_shadow(4.35, 0.35, 1.4, 1.4, ox, oy, scale, opacity=t["shadow_opacity"]),
        iso_shadow(2.45, 2.45, 1.2, 1.2, ox, oy, scale, opacity="0.25"),
        iso_shadow(4.35, 4.35, 1.4, 1.4, ox, oy, scale, opacity=t["shadow_opacity"]),
        iso_conduit([(1.1, 1.7, 0.45), (2.7, 2.7, 0.45)], t["edge"], t["cyan"], ox, oy, scale, delay=0.0),
        iso_conduit([(1.7, 4.8, 0.45), (2.9, 3.2, 0.45)], t["edge"], t["violet"], ox, oy, scale, delay=0.7),
        iso_conduit([(3.2, 2.9, 0.45), (4.5, 1.6, 0.45)], t["edge"], t["emerald"], ox, oy, scale, delay=1.2),
        iso_conduit([(3.3, 3.3, 0.45), (4.5, 4.5, 0.45)], t["edge"], t["amber"], ox, oy, scale, delay=1.7),
    ])

    parts.append('  <g class="float-a">')
    parts.append(iso_prism(0.35, 0.35, 0.30, 1.4, 1.4, 0.48, t["cyan_top"], t["cyan_left"], t["cyan_right"], t["card"], ox, oy, scale))
    parts.append(iso_prism(0.45, 0.45, 0.98, 1.2, 1.2, 0.45, t["cyan_top"], t["cyan_left"], t["cyan_right"], t["card"], ox, oy, scale))
    parts.append("  </g>")

    parts.append(iso_prism(2.45, 2.45, 0.12, 1.15, 1.15, 0.24, t["elevated"], t["border"], t["border_soft"], t["cyan"], ox, oy, scale))
    nx_p = iso_project(3.02, 3.02, 0.38, ox, oy, scale)
    parts.append(f'  <circle cx="{nx_p[0]:.1f}" cy="{nx_p[1]:.1f}" r="4.2" fill="{t["cyan"]}" class="led-fast"/>')
    parts.append(f'  <circle cx="{nx_p[0]:.1f}" cy="{nx_p[1]:.1f}" r="4.2" fill="none" stroke="{t["cyan"]}" stroke-width="1.2" class="ripple-ring"/>')

    parts.append('  <g class="float-c">')
    parts.append(iso_prism(0.35, 4.35, 0.28, 1.4, 1.4, 0.95, t["violet_top"], t["violet_left"], t["violet_right"], t["card"], ox, oy, scale))
    parts.append(iso_prism(0.55, 4.55, 1.38, 1.0, 1.0, 0.28, t["violet_top"], t["violet_left"], t["violet_right"], t["card"], ox, oy, scale))
    parts.append("  </g>")

    parts.append('  <g class="float-d">')
    parts.append(iso_prism(4.35, 0.35, 0.28, 1.4, 1.4, 1.05, t["emerald_top"], t["emerald_left"], t["emerald_right"], t["card"], ox, oy, scale))
    parts.append(iso_prism(4.65, 0.65, 1.46, 0.8, 0.8, 0.26, t["emerald_top"], t["emerald_left"], t["emerald_right"], t["card"], ox, oy, scale))
    parts.append("  </g>")

    parts.append('  <g class="float-b">')
    parts.append(iso_prism(4.35, 4.35, 0.28, 1.4, 1.4, 0.90, t["amber_top"], t["amber_left"], t["amber_right"], t["card"], ox, oy, scale))
    parts.append(iso_prism(4.55, 4.55, 1.28, 1.0, 1.0, 0.34, t["amber_top"], t["amber_left"], t["amber_right"], t["card"], ox, oy, scale))
    parts.append("  </g>")

    hud_labels = [
        (656, 42, copy["iso_nodes"]["data"], "cyan"),
        (518, 232, copy["iso_nodes"]["apps"], "violet"),
        (794, 232, copy["iso_nodes"]["qa"], "emerald"),
        (656, 320, copy["iso_nodes"]["kafka"], "amber"),
    ]
    for lx, ly, ltext, lkey in hud_labels:
        lw = 104
        col = t[lkey]
        soft = t[f"{lkey}_soft"]
        parts.extend([
            f'  <rect x="{lx - lw / 2:.1f}" y="{ly}" width="{lw}" height="21" rx="6" fill="{soft}" stroke="{col}" stroke-width="1"/>',
            f'  <text x="{lx}" y="{ly + 14}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{col}">{esc(ltext)}</text>',
        ])

    return svg_wrap(w, h, "\n".join(parts), copy["hero_alt"])


def render_experience(t: dict[str, str], copy: dict[str, Any]) -> str:
    w, h = 880, 324
    parts = frame_shell(w, h, "exp", t, copy["exp_header"], copy["exp_sub"], "amber")

    # Subtle animated conduits connecting the 2x2 milestone grid
    conduits = [
        ("M 432 114 L 448 114", "amber", 0.0),
        ("M 432 246 L 448 246", "emerald", 1.1),
        ("M 228 170 L 228 188", "cyan", 0.5),
        ("M 652 170 L 652 188", "violet", 1.6),
    ]
    for cd, ckey, delay in conduits:
        parts.extend([
            f'  <path d="{cd}" fill="none" stroke="{t["edge"]}" stroke-width="1.6" stroke-dasharray="3 3"/>',
            f'  <path d="{cd}" fill="none" stroke="{t[ckey]}" stroke-width="2.4" stroke-linecap="round" pathLength="100" stroke-dasharray="28 72" class="conduit-pulse" style="animation-delay:{delay:.1f}s"/>',
        ])

    coords = [(24, 56), (448, 56), (24, 188), (448, 188)]
    cw, ch = 408, 114
    for idx, ((bx, by), (stage, period, ckey, is_active, title, line1, line2)) in enumerate(zip(coords, copy["exp_cards"])):
        col = t[ckey]
        soft = t[f"{ckey}_soft"]
        pw = max(84, int(len(period) * 6.0 + 18))
        px = bx + cw - 14 - pw

        parts.extend([
            f'  <rect x="{bx}" y="{by + 3}" width="{cw}" height="{ch}" rx="11" fill="{t["bezel"]}"/>',
            f'  <rect x="{bx}" y="{by}" width="{cw}" height="{ch}" rx="11" fill="{t["card"]}" stroke="{col if is_active else t["border"]}" stroke-width="{"1.3" if is_active else "1.1"}"/>',
            f'  <rect x="{bx}" y="{by}" width="{cw}" height="3.5" rx="1.75" fill="{col}"/>',
            f'  <text x="{bx + 14}" y="{by + 25}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{col}">{esc(stage)}</text>',
            f'  <rect x="{px}" y="{by + 12}" width="{pw}" height="19" rx="5" fill="{soft}" stroke="{col}" stroke-width="0.8"/>',
            f'  <text x="{px + pw / 2:.1f}" y="{by + 24.5}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" fill="{col}">{esc(period)}</text>',
        ])
        if is_active:
            parts.extend([
                f'  <circle cx="{px - 12}" cy="{by + 21.5}" r="3.2" fill="{col}" class="led-fast"/>',
                f'  <circle cx="{px - 12}" cy="{by + 21.5}" r="3.2" fill="none" stroke="{col}" stroke-width="1.1" class="ripple-ring"/>',
            ])
        else:
            parts.append(
                f'  <circle cx="{px - 12}" cy="{by + 21.5}" r="2.8" fill="{col}" class="led-pulse" style="animation-delay:{idx * 0.4:.1f}s"/>'
            )

        parts.extend([
            f'  <text x="{bx + 14}" y="{by + 51}" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="{t["text"]}">{esc(title)}</text>',
            f'  <text x="{bx + 14}" y="{by + 74}" font-family="{FONT_SANS}" font-size="11.3" fill="{t["secondary"]}">{esc(line1)}</text>',
            f'  <text x="{bx + 14}" y="{by + 92}" font-family="{FONT_SANS}" font-size="11.3" fill="{t["secondary"]}">{esc(line2)}</text>',
        ])

    return svg_wrap(w, h, "\n".join(parts), copy["exp_alt"])


def render_stack(t: dict[str, str], copy: dict[str, Any]) -> str:
    w, h = 880, 384
    parts = frame_shell(w, h, "stack", t, copy["stack_header"], copy["stack_sub"], "cyan")

    card_boxes = [
        (24, 56, 344, 146),
        (512, 56, 344, 146),
        (24, 218, 344, 146),
        (512, 218, 344, 146),
    ]
    conduits = [
        ("M 368 129 L 402 129 L 424 186", "cyan", 0.0),
        ("M 512 129 L 478 129 L 456 186", "amber", 0.7),
        ("M 368 291 L 402 291 L 424 234", "violet", 1.3),
        ("M 512 291 L 478 291 L 456 234", "emerald", 1.9),
    ]
    for path_d, ckey, delay in conduits:
        parts.extend([
            f'  <path d="{path_d}" fill="none" stroke="{t["edge"]}" stroke-width="1.6" stroke-dasharray="4 3"/>',
            f'  <path d="{path_d}" fill="none" stroke="{t[ckey]}" stroke-width="2.6" stroke-linecap="round" pathLength="100" stroke-dasharray="18 82" class="conduit-pulse" style="animation-delay:{delay:.1f}s"/>',
        ])

    for idx, ((bx, by, bw, bh), (dtitle, ckey, items)) in enumerate(zip(card_boxes, copy["stack_domains"])):
        col = t[ckey]
        soft = t[f"{ckey}_soft"]
        parts.extend([
            f'  <rect x="{bx}" y="{by + 3}" width="{bw}" height="{bh}" rx="11" fill="{t["bezel"]}"/>',
            f'  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.1"/>',
            f'  <rect x="{bx}" y="{by}" width="{bw}" height="3.5" rx="1.75" fill="{col}"/>',
            f'  <rect x="{bx + 12}" y="{by + 12}" width="186" height="20" rx="5" fill="{soft}"/>',
            f'  <text x="{bx + 21}" y="{by + 25.5}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{col}">{esc(dtitle)}</text>',
            f'  <circle cx="{bx + bw - 16}" cy="{by + 22}" r="3.2" fill="{col}" class="led-pulse" style="animation-delay:{idx * 0.45:.2f}s"/>',
        ])
        cx = bx + 12
        cy = by + 44
        max_x = bx + bw - 12
        for item in items:
            iw = max(46, int(len(item) * 6.5 + 18))
            if cx + iw > max_x:
                cx = bx + 12
                cy += 29
            parts.extend([
                f'  <rect x="{cx}" y="{cy + 2}" width="{iw}" height="22" rx="6" fill="{t["chip_lip"]}"/>',
                f'  <rect x="{cx}" y="{cy}" width="{iw}" height="21" rx="6" fill="{t["chip_bg"]}" stroke="{t["border_soft"]}" stroke-width="1"/>',
                f'  <text x="{cx + iw / 2:.1f}" y="{cy + 14}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" fill="{t["text"]}">{esc(item)}</text>',
            ])
            cx += iw + 6

    cox, coy, cscale = 440.0, 186.0, 20.0
    parts.append(iso_shadow(0.0, 0.0, 1.5, 1.5, cox, coy + 36, cscale, opacity=t["shadow_opacity"]))
    parts.append('  <g class="float-a">')
    parts.append(iso_prism(0.0, 0.0, 0.0, 1.45, 1.45, 0.35, t["emerald_top"], t["emerald_left"], t["emerald_right"], t["card"], cox, coy + 26, cscale))
    parts.append(iso_prism(0.1, 0.1, 0.45, 1.25, 1.25, 0.35, t["amber_top"], t["amber_left"], t["amber_right"], t["card"], cox, coy + 26, cscale))
    parts.append(iso_prism(0.2, 0.2, 0.90, 1.05, 1.05, 0.38, t["cyan_top"], t["cyan_left"], t["cyan_right"], t["card"], cox, coy + 26, cscale))
    parts.append("  </g>")
    parts.extend([
        f'  <rect x="405" y="259" width="70" height="20" rx="6" fill="{t["cyan_soft"]}" stroke="{t["cyan"]}" stroke-width="1"/>',
        f'  <text x="440" y="272.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{t["cyan"]}">{esc(copy["stack_core"])}</text>',
    ])

    return svg_wrap(w, h, "\n".join(parts), copy["stack_alt"])


def render_project_bookmatch(t: dict[str, str], copy: dict[str, Any]) -> str:
    w, h = 432, 294
    parts = [
        "  <defs>",
        f'    <clipPath id="bm-card-clip"><rect x="1" y="1" width="{w - 4}" height="{h - 7}" rx="13"/></clipPath>',
        f'    <clipPath id="bm-vp-clip"><rect x="14" y="48" width="402" height="128" rx="9"/></clipPath>',
        '    <pattern id="bm-grid" width="24" height="24" patternUnits="userSpaceOnUse">',
        f'      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid"]}" stroke-width="0.7"/>',
        "    </pattern>",
        "  </defs>",
        f'  <rect x="3" y="5" width="{w - 6}" height="{h - 6}" rx="14" fill="{t["bezel"]}"/>',
        f'  <rect x="1" y="1" width="{w - 4}" height="{h - 7}" rx="14" fill="{t["canvas"]}" stroke="{t["border"]}" stroke-width="1.2"/>',
        '  <g clip-path="url(#bm-card-clip)">',
        f'    <rect x="1" y="1" width="{w - 4}" height="{h - 7}" fill="url(#bm-grid)"/>',
        f'    <rect x="1" y="1" width="{w - 4}" height="34" fill="{t["elevated"]}"/>',
        f'    <line x1="1" y1="35" x2="{w - 3}" y2="35" stroke="{t["border"]}"/>',
        "  </g>",
        f'  <circle cx="18" cy="18" r="3.4" fill="{t["cyan"]}" class="led-pulse"/>',
        f'  <text x="30" y="21.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["cyan"]}">{esc(copy["bm_tag"])}</text>',
        f'  <rect x="332" y="9" width="84" height="18" rx="5" fill="{t["cyan_soft"]}" stroke="{t["cyan"]}" stroke-width="0.9"/>',
        f'  <text x="374" y="21" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t["cyan"]}">{esc(copy["bm_cta"])}</text>',
        # Recessed 3D viewport
        f'  <rect x="14" y="48" width="402" height="128" rx="9" fill="{t["viewport"]}" stroke="{t["border_soft"]}"/>',
        '  <g clip-path="url(#bm-vp-clip)">',
        '    <rect x="14" y="48" width="402" height="128" fill="url(#bm-grid)"/>',
        "  </g>",
    ]

    iox, ioy, iscale = 112.0, 116.0, 17.0
    parts.append(iso_shadow(0.0, 0.0, 1.8, 1.8, iox, ioy + 28, iscale, opacity=t["shadow_opacity"]))
    tier_styles = [
        (0.00, "cyan", "float-c"),
        (0.42, "emerald", "float-b"),
        (0.84, "amber", "float-d"),
        (1.26, "violet", "float-a"),
    ]
    for tz, ckey, fcls in tier_styles:
        parts.append(f'  <g class="{fcls}">')
        parts.append(
            iso_prism(0.0, 0.0, tz, 1.8, 1.8, 0.24, t[f"{ckey}_top"], t[f"{ckey}_left"], t[f"{ckey}_right"], t["card"], iox, ioy + 24, iscale)
        )
        parts.append("  </g>")

    parts.append('  <path d="M 206 68 L 206 156" fill="none" stroke="#334155" stroke-width="1.5" stroke-dasharray="3 3"/>')
    parts.append('  <path d="M 206 68 L 206 156" fill="none" stroke="#38BDF8" stroke-width="2.4" stroke-linecap="round" pathLength="100" stroke-dasharray="22 78" class="conduit-pulse"/>')

    ly = 60
    for idx, (tier_k, tier_v, ckey) in enumerate(copy["bm_layers"]):
        col = t[ckey]
        parts.extend([
            f'  <circle cx="206" cy="{ly + 10}" r="3.4" fill="{col}" class="led-pulse" style="animation-delay:{idx * 0.35:.2f}s"/>',
            f'  <rect x="218" y="{ly}" width="184" height="20" rx="5" fill="{t["card"]}" stroke="{t["border_soft"]}" stroke-width="0.9"/>',
            f'  <text x="227" y="{ly + 13.5}" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" fill="{col}">{esc(tier_k)}</text>',
            f'  <text x="282" y="{ly + 13.5}" font-family="{FONT_SANS}" font-size="9.8" font-weight="600" fill="{t["text"]}">{esc(tier_v)}</text>',
        ])
        ly += 25

    parts.extend([
        f'  <text x="16" y="204" font-family="{FONT_SANS}" font-size="18" font-weight="800" fill="{t["text"]}" letter-spacing="-0.02em">BookMatch</text>',
        f'  <text x="16" y="224" font-family="{FONT_SANS}" font-size="11.4" fill="{t["secondary"]}">{esc(copy["bm_desc"])}</text>',
    ])

    tx = 16
    for tag in copy["bm_tags"]:
        tw = max(44, int(len(tag) * 6.0 + 14))
        parts.extend([
            f'  <rect x="{tx}" y="246" width="{tw}" height="21" rx="5" fill="{t["chip_bg"]}" stroke="{t["border_soft"]}"/>',
            f'  <text x="{tx + tw / 2:.1f}" y="259.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="600" fill="{t["secondary"]}">{esc(tag)}</text>',
        ])
        tx += tw + 5

    return svg_wrap(w, h, "\n".join(parts), copy["bm_alt"])


def render_project_seismic(t: dict[str, str], copy: dict[str, Any]) -> str:
    w, h = 432, 294
    parts = [
        "  <defs>",
        f'    <clipPath id="seis-card-clip"><rect x="1" y="1" width="{w - 4}" height="{h - 7}" rx="13"/></clipPath>',
        '    <clipPath id="seis-vp-clip"><rect x="14" y="48" width="402" height="128" rx="9"/></clipPath>',
        '    <pattern id="seis-grid" width="24" height="24" patternUnits="userSpaceOnUse">',
        f'      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid"]}" stroke-width="0.7"/>',
        "    </pattern>",
        '    <linearGradient id="seis-trace" x1="0%" y1="0%" x2="100%" y2="0%">',
        '      <stop offset="0%" stop-color="#38BDF8"/>',
        '      <stop offset="55%" stop-color="#F59E0B"/>',
        '      <stop offset="100%" stop-color="#38BDF8"/>',
        "    </linearGradient>",
        "  </defs>",
        f'  <rect x="3" y="5" width="{w - 6}" height="{h - 6}" rx="14" fill="{t["bezel"]}"/>',
        f'  <rect x="1" y="1" width="{w - 4}" height="{h - 7}" rx="14" fill="{t["canvas"]}" stroke="{t["border"]}" stroke-width="1.2"/>',
        '  <g clip-path="url(#seis-card-clip)">',
        f'    <rect x="1" y="1" width="{w - 4}" height="{h - 7}" fill="url(#seis-grid)"/>',
        f'    <rect x="1" y="1" width="{w - 4}" height="34" fill="{t["elevated"]}"/>',
        f'    <line x1="1" y1="35" x2="{w - 3}" y2="35" stroke="{t["border"]}"/>',
        "  </g>",
        f'  <circle cx="18" cy="18" r="3.4" fill="{t["amber"]}" class="led-pulse"/>',
        f'  <text x="30" y="21.5" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["amber"]}">{esc(copy["seis_tag"])}</text>',
        f'  <rect x="332" y="9" width="84" height="18" rx="5" fill="{t["amber_soft"]}" stroke="{t["amber"]}" stroke-width="0.9"/>',
        f'  <text x="374" y="21" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.4" font-weight="700" fill="{t["amber"]}">{esc(copy["seis_cta"])}</text>',
        # Tectonic Dark HUD viewport
        f'  <rect x="14" y="48" width="402" height="128" rx="9" fill="#060A13" stroke="{t["border"]}"/>',
        '  <g clip-path="url(#seis-vp-clip)">',
    ]

    gox, goy, gscale = 338.0, 76.0, 14.0
    for s in range(5):
        a = iso_project(s, 0.0, 0.0, gox, goy, gscale)
        b = iso_project(s, 4.0, 0.0, gox, goy, gscale)
        c = iso_project(0.0, s, 0.0, gox, goy, gscale)
        d = iso_project(4.0, s, 0.0, gox, goy, gscale)
        parts.append(f'    <line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#162844" stroke-width="0.9"/>')
        parts.append(f'    <line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{d[0]:.1f}" y2="{d[1]:.1f}" stroke="#162844" stroke-width="0.9"/>')

    ep = iso_project(2.0, 2.0, 0.0, gox, goy, gscale)
    parts.extend([
        f'    <ellipse cx="{ep[0]:.1f}" cy="{ep[1]:.1f}" rx="14" ry="8" fill="none" stroke="#F59E0B" stroke-width="1.4" class="ripple-ring"/>',
        f'    <ellipse cx="{ep[0]:.1f}" cy="{ep[1]:.1f}" rx="14" ry="8" fill="none" stroke="#FB7185" stroke-width="1.2" class="ripple-ring-delay"/>',
        f'    <circle cx="{ep[0]:.1f}" cy="{ep[1]:.1f}" r="3.4" fill="#F59E0B"/>',
    ])

    base_y = 162
    bar_count = 24
    trace_pts: list[str] = []
    for i in range(bar_count):
        bx = 26 + i * 10.2
        norm = i / bar_count
        amp = 12 + 44 * math.exp(-((norm - 0.56) ** 2) / 0.018) + 12 * abs(math.sin(i * 0.8))
        bar_col = "#F59E0B" if amp > 38 else "#38BDF8"
        delay = (i % 6) * 0.18
        parts.append(
            f'    <rect x="{bx:.1f}" y="{base_y - amp:.1f}" width="5.2" height="{amp:.1f}" rx="1.5" '
            f'fill="{bar_col}" opacity="0.86" class="bar-pulse" style="animation-delay:{delay:.2f}s"/>'
        )
        trace_pts.append(f"{bx + 2.6:.1f},{base_y - amp - 5:.1f}")

    trace_d = "M " + " L ".join(trace_pts)
    parts.extend([
        f'    <path d="{trace_d}" fill="none" stroke="url(#seis-trace)" stroke-width="1.5" opacity="0.85"/>',
        f'    <path d="{trace_d}" fill="none" stroke="#F8FAFC" stroke-width="2.4" stroke-linecap="round" pathLength="100" stroke-dasharray="14 86" class="conduit-pulse"/>',
        "  </g>",
        f'  <text x="26" y="67" font-family="{FONT_MONO}" font-size="9" font-weight="600" fill="#94A3B8">{esc(copy["seis_hud"])}</text>',
        f'  <circle cx="364" cy="63.5" r="3" fill="#FB7185" class="led-fast"/>',
        f'  <text x="372" y="67" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="#FB7185">{esc(copy["seis_live"])}</text>',
        f'  <text x="16" y="204" font-family="{FONT_SANS}" font-size="18" font-weight="800" fill="{t["text"]}" letter-spacing="-0.02em">{esc(copy["seis_title"])}</text>',
        f'  <text x="16" y="224" font-family="{FONT_SANS}" font-size="11.4" fill="{t["secondary"]}">{esc(copy["seis_desc"])}</text>',
    ])

    tx = 16
    for tag in copy["seis_tags"]:
        tw = max(48, int(len(tag) * 6.0 + 16))
        parts.extend([
            f'  <rect x="{tx}" y="246" width="{tw}" height="21" rx="5" fill="{t["chip_bg"]}" stroke="{t["border_soft"]}"/>',
            f'  <text x="{tx + tw / 2:.1f}" y="259.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="600" fill="{t["secondary"]}">{esc(tag)}</text>',
        ])
        tx += tw + 6

    return svg_wrap(w, h, "\n".join(parts), copy["seis_alt"])


def render_project_android(t: dict[str, str], copy: dict[str, Any]) -> str:
    w, h = 880, 74
    v = t["violet"]
    vsoft = t["violet_soft"]
    cta_w = 148
    cta_x = w - 20 - cta_w
    parts = [
        "  <defs>",
        f'    <clipPath id="and-clip"><rect x="1" y="1" width="{w - 2}" height="{h - 6}" rx="12"/></clipPath>',
        '    <pattern id="and-grid" width="24" height="24" patternUnits="userSpaceOnUse">',
        f'      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t["grid"]}" stroke-width="0.7"/>',
        "    </pattern>",
        "  </defs>",
        f'  <rect x="2" y="4" width="{w - 4}" height="{h - 5}" rx="13" fill="{t["bezel"]}"/>',
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 5}" rx="13" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.1"/>',
        '  <g clip-path="url(#and-clip)">',
        f'    <rect x="1" y="1" width="{w - 2}" height="{h - 6}" fill="url(#and-grid)"/>',
        f'    <rect x="1" y="1" width="{w - 2}" height="3.5" fill="{v}"/>',
        "  </g>",
        f'  <circle cx="22" cy="35" r="3.6" fill="{v}" class="led-pulse"/>',
        f'  <rect x="36" y="24" width="160" height="21" rx="5" fill="{vsoft}"/>',
        f'  <text x="116" y="38" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.2" font-weight="700" fill="{v}">{esc(copy["and_tag"])}</text>',
        f'  <text x="210" y="39" font-family="{FONT_SANS}" font-size="14.5" font-weight="700" fill="{t["text"]}">{esc(copy["and_title"])}</text>',
        f'  <text x="368" y="38.5" font-family="{FONT_SANS}" font-size="11.5" fill="{t["secondary"]}">{esc(copy["and_desc"])}</text>',
        f'  <rect x="{cta_x}" y="22" width="{cta_w}" height="24" rx="6" fill="{vsoft}" stroke="{v}" stroke-width="0.9"/>',
        f'  <text x="{cta_x + cta_w / 2:.1f}" y="37" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{v}">{esc(copy["and_cta"])}</text>',
    ]
    return svg_wrap(w, h, "\n".join(parts), copy["and_alt"])


def render_telemetry(t: dict[str, str], copy: dict[str, Any], tel: dict[str, Any]) -> str:
    w, h = 880, 308
    cmd = copy["tel_cmd"]
    cursor_x = 40 + len(cmd) * 6.2 + 6
    mode_label = copy["tel_mode_live"] if tel["mode"] == "LIVE SYNC" else copy["tel_mode_snapshot"]

    parts = frame_shell(
        w,
        h,
        "tel",
        t,
        copy["tel_header"],
        copy["tel_sub"],
        "emerald",
        extra_defs=f'    <clipPath id="tel-left-clip"><rect x="24" y="54" width="436" height="232" rx="11"/></clipPath>',
    )

    parts.extend([
        f'  <rect x="26" y="57" width="436" height="232" rx="11" fill="{t["bezel"]}"/>',
        f'  <rect x="24" y="54" width="436" height="232" rx="11" fill="{t["card"]}" stroke="{t["border"]}"/>',
        '  <g clip-path="url(#tel-left-clip)">',
        f'    <rect x="24" y="54" width="436" height="32" fill="{t["elevated"]}"/>',
        f'    <line x1="24" y1="86" x2="460" y2="86" stroke="{t["border"]}"/>',
        "  </g>",
        f'  <circle cx="42" cy="70" r="4.2" fill="{t["rose"]}"/>',
        f'  <circle cx="56" cy="70" r="4.2" fill="{t["amber"]}"/>',
        f'  <circle cx="70" cy="70" r="4.2" fill="{t["emerald"]}"/>',
        f'  <text x="86" y="73.5" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["muted"]}">{esc(copy["tel_title"])}</text>',
        f'  <rect x="386" y="61" width="60" height="18" rx="5" fill="{t["emerald_soft"]}" stroke="{t["emerald"]}" stroke-width="0.9"/>',
        f'  <circle cx="396" cy="70" r="2.6" fill="{t["emerald"]}" class="led-fast"/>',
        f'  <text x="422" y="73" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["emerald"]}">{esc(copy["tel_online"])}</text>',
    ])

    ry = 112
    for rkey, rval, ckey in copy["tel_rows"]:
        col = t[ckey]
        soft = t[f"{ckey}_soft"]
        parts.extend([
            f'  <rect x="40" y="{ry - 11}" width="54" height="16" rx="4" fill="{soft}"/>',
            f'  <text x="67" y="{ry}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.6" font-weight="700" fill="{col}">{esc(rkey)}</text>',
            f'  <text x="104" y="{ry}" font-family="{FONT_MONO}" font-size="10.2" fill="{t["text"]}">{esc(rval)}</text>',
        ])
        ry += 28

    parts.extend([
        f'  <line x1="40" y1="248" x2="444" y2="248" stroke="{t["border_soft"]}"/>',
        f'  <text x="40" y="270" font-family="{FONT_MONO}" font-size="10" font-weight="600" fill="{t["cyan"]}">{esc(cmd)}</text>',
        f'  <rect x="{cursor_x:.1f}" y="260" width="6.5" height="12" rx="1" fill="{t["emerald"]}" class="cursor-blink"/>',
        # Right Stack Share Pane
        f'  <rect x="476" y="57" width="380" height="232" rx="11" fill="{t["bezel"]}"/>',
        f'  <rect x="474" y="54" width="380" height="232" rx="11" fill="{t["card"]}" stroke="{t["border"]}"/>',
        f'  <text x="492" y="76" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t["cyan"]}">{esc(copy["tel_right"])}</text>',
        f'  <rect x="768" y="62" width="70" height="18" rx="5" fill="{t["cyan_soft"]}" stroke="{t["cyan"]}" stroke-width="0.9"/>',
        f'  <text x="803" y="74" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["cyan"]}">{esc(mode_label)}</text>',
    ])

    spark_heights = [11, 16, 13, 21, 18, 25, 19, 24, 15, 22, 26, 20]
    spark_colors = [t["cyan"], t["violet"], t["amber"], t["emerald"]]
    for i, sh in enumerate(spark_heights):
        sx = 492 + i * 11
        sc = spark_colors[i % len(spark_colors)]
        parts.append(
            f'  <rect x="{sx}" y="{114 - sh}" width="6.5" height="{sh}" rx="1.5" fill="{sc}" opacity="0.88" class="bar-pulse" style="animation-delay:{i * 0.14:.2f}s"/>'
        )

    parts.extend([
        f'  <text x="646" y="102" font-family="{FONT_MONO}" font-size="9" fill="{t["muted"]}">{esc(copy["tel_repos"])}</text>',
        f'  <text x="646" y="115" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{t["text"]}">{tel["repos"]}</text>',
        f'  <text x="708" y="102" font-family="{FONT_MONO}" font-size="9" fill="{t["muted"]}">{esc(copy["tel_stars"])}</text>',
        f'  <text x="708" y="115" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{t["amber"]}">{tel["stars"]}</text>',
        f'  <text x="772" y="102" font-family="{FONT_MONO}" font-size="9" fill="{t["muted"]}">{esc(copy["tel_sync"])}</text>',
        f'  <text x="772" y="115" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{t["emerald"]}">{esc(tel["updated"])}</text>',
        f'  <line x1="492" y1="129" x2="836" y2="129" stroke="{t["border_soft"]}"/>',
    ])

    bar_y = 148
    bar_w_max = 216
    for lang_name, pct, ckey in tel["languages"][:5]:
        col = t[ckey]
        fill_w = max(14, round(bar_w_max * min(100, pct) / 100))
        parts.extend([
            f'  <text x="492" y="{bar_y + 9}" font-family="{FONT_MONO}" font-size="9.6" font-weight="600" fill="{t["text"]}">{esc(lang_name)}</text>',
            f'  <rect x="590" y="{bar_y}" width="{bar_w_max}" height="10" rx="5" fill="{t["elevated"]}"/>',
            f'  <rect x="590" y="{bar_y}" width="{fill_w}" height="10" rx="5" fill="{col}" opacity="0.92"/>',
            f'  <text x="836" y="{bar_y + 9}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.4" font-weight="700" fill="{col}">{pct}%</text>',
        ])
        bar_y += 28

    return svg_wrap(w, h, "\n".join(parts), copy["tel_alt"])


def render_connect_card(t: dict[str, str], title: str, subtitle: str, ckey: str, icon_paths: str) -> str:
    w, h = 210, 62
    col = t[ckey]
    soft = t[f"{ckey}_soft"]
    return svg_wrap(
        w,
        h,
        "\n".join([
            "  <defs>",
            f'    <clipPath id="dock-clip"><rect x="1" y="1" width="{w - 2}" height="{h - 5}" rx="10"/></clipPath>',
            '    <pattern id="dock-grid" width="16" height="16" patternUnits="userSpaceOnUse">',
            f'      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="{t["grid"]}" stroke-width="0.6"/>',
            "    </pattern>",
            '    <linearGradient id="dock-sheen" x1="0%" y1="0%" x2="100%" y2="0%">',
            '      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>',
            '      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.16"/>',
            '      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>',
            "    </linearGradient>",
            "  </defs>",
            f'  <rect x="2" y="4" width="{w - 4}" height="{h - 5}" rx="11" fill="{t["bezel"]}"/>',
            f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 5}" rx="11" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.1"/>',
            '  <g clip-path="url(#dock-clip)">',
            f'    <rect x="1" y="1" width="{w - 2}" height="{h - 5}" fill="url(#dock-grid)"/>',
            f'    <rect x="1" y="1" width="{w - 2}" height="3" fill="{col}"/>',
            f'    <rect x="0" y="0" width="48" height="{h}" fill="url(#dock-sheen)" class="sheen-sweep"/>',
            "  </g>",
            f'  <rect x="12" y="14" width="32" height="32" rx="8" fill="{soft}" stroke="{col}" stroke-width="0.8"/>',
            f'  <g transform="translate(20, 22)" fill="{col}">{icon_paths}</g>',
            f'  <text x="54" y="27" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{t["text"]}">{esc(title)}</text>',
            f'  <text x="54" y="42.5" font-family="{FONT_MONO}" font-size="9" font-weight="500" fill="{t["muted"]}">{esc(subtitle)}</text>',
            f'  <circle cx="{w - 13}" cy="16" r="2.8" fill="{col}" class="led-pulse"/>',
        ]),
        f"{title} — {subtitle}",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate unified 3D isometric SVG assets for GitHub profile README.")
    parser.add_argument(
        "--fetch-github",
        action="store_true",
        default=os.environ.get("FETCH_GITHUB") == "1",
        help="Fetch live repository and language telemetry from GitHub API.",
    )
    args = parser.parse_args()

    telemetry = fetch_github_telemetry() if args.fetch_github else dict(DEFAULT_TELEMETRY)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    count = 0

    icon_github = (
        '<path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 '
        '0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.'
        '63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 '
        '0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 '
        '1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 '
        '3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8-8-8z"/>'
    )
    icon_linkedin = (
        '<path d="M1.5 0h13A1.5 1.5 0 0 1 16 1.5v13a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 0 14.5v-13A1.5 1.5 0 0 1 1.5 0zM4.8 '
        '6.2H2.5v7.3h2.3V6.2zm-1.15-3.7a1.33 1.33 0 1 0 0 2.66 1.33 1.33 0 0 0 0-2.66zM13.5 9.3c0-2.1-1.12-3.25-2.77-3.25-1.27 '
        '0-1.85.7-2.17 1.2V6.2H6.35c.03.65 0 7.3 0 7.3h2.2V9.43c0-.22.02-.44.08-.6.18-.44.58-.9 1.26-.9.89 0 1.25.68 1.25 1.67v3.9h2.36V9.3z"/>'
    )
    icon_cv = (
        '<path d="M3 1.5A1.5 1.5 0 0 1 4.5 0h5.586a1.5 1.5 0 0 1 1.06.44l2.415 2.414a1.5 1.5 0 0 1 .439 1.06V14.5A1.5 1.5 0 0 1 12.5 16h-8A1.5 '
        '1.5 0 0 1 3 14.5v-13zm2 4.5v1.3h6V6H5zm0 3v1.3h6V9H5zm0 3v1.3h4V12H5z"/>'
    )
    icon_mail = (
        '<path d="M1.5 2A1.5 1.5 0 0 0 0 3.5v9A1.5 1.5 0 0 0 1.5 14h13a1.5 1.5 0 0 0 1.5-1.5v-9A1.5 1.5 0 0 0 14.5 2h-13zm0 '
        '1.7 6.5 4.33 6.5-4.33V5.1L8 9.43 1.5 5.1V3.7z"/>'
    )

    for lang, copy in COPY.items():
        suffix = copy["suffix"]
        for theme_name, theme in THEMES.items():
            outputs = {
                f"hero-{theme_name}{suffix}.svg": render_hero(theme, copy),
                f"experience-{theme_name}{suffix}.svg": render_experience(theme, copy),
                f"stack-{theme_name}{suffix}.svg": render_stack(theme, copy),
                f"project-bookmatch-{theme_name}{suffix}.svg": render_project_bookmatch(theme, copy),
                f"project-seismic-{theme_name}{suffix}.svg": render_project_seismic(theme, copy),
                f"project-android-{theme_name}{suffix}.svg": render_project_android(theme, copy),
                f"telemetry-{theme_name}{suffix}.svg": render_telemetry(theme, copy, telemetry),
                f"btn-cv-{theme_name}{suffix}.svg": render_connect_card(theme, copy["btn_cv_title"], copy["btn_cv_sub"], "emerald", icon_cv),
                f"btn-email-{theme_name}{suffix}.svg": render_connect_card(theme, copy["btn_mail_title"], copy["btn_mail_sub"], "amber", icon_mail),
            }
            if lang == "en":
                outputs[f"btn-github-{theme_name}.svg"] = render_connect_card(theme, "GitHub", "@SamuelMarquezRuiz", "cyan", icon_github)
                outputs[f"btn-linkedin-{theme_name}.svg"] = render_connect_card(theme, "LinkedIn", "samuel-marquez-ruiz", "violet", icon_linkedin)

            for fname, content in outputs.items():
                (ASSETS_DIR / fname).write_text(content, encoding="utf-8")
                count += 1

    print(f"Generated {count} unified SVG assets in {ASSETS_DIR} (mode={telemetry['mode']})")


if __name__ == "__main__":
    main()
