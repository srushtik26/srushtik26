"""
Build and optionally refresh verified project metadata in data/projects.json.

All project descriptions, stacks, links, and metrics are strictly grounded in
Srushti Kadam's verified GitHub repositories and portfolio (srushti26.vercel.app).
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import urllib.error
import urllib.request
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("generate_project_data")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "data" / "projects.json"

VERIFIED_PROJECTS = [
    {
        "id": "marketpulse",
        "card_file": "project_marketpulse.svg",
        "name": "MarketPulse",
        "repo_full_name": "srushtik26/investment-news-briefing",
        "category": "FINTECH · AI PIPELINE",
        "badge": "1,264 TESTS · LIVE",
        "tagline": "Automated Investment Committee News Briefing System",
        "problem": "Eliminates financial news noise and LLM hallucinations via a 13-stage hybrid AI + deterministic Python pipeline with 20/20 validation checks and daily delivery.",
        "stack": ["Python", "Gemini AI", "FastAPI", "SQLite", "GitHub Actions"],
        "github": "https://github.com/srushtik26/investment-news-briefing",
        "demo": "https://plutus-news.vercel.app",
        "accent": "pink",
    },
    {
        "id": "portfolio",
        "card_file": "project_portfolio.svg",
        "name": "Portfolio Monitor",
        "repo_full_name": "srushtik26/Portfolio-Monitor",
        "category": "FINTECH · FULL-STACK",
        "badge": "NSE & BSE TERMINAL",
        "tagline": "Institutional Equity Price-Monitoring & Target-Alert Terminal",
        "problem": "Tracks Indian NSE/BSE equities with backend-enforced Base & Bull target triggers, cooldown/re-arm policies, and Docker + Caddy HTTPS deployment.",
        "stack": ["React", "TypeScript", "FastAPI", "PostgreSQL", "Docker"],
        "github": "https://github.com/srushtik26/Portfolio-Monitor",
        "demo": "",
        "accent": "lavender",
    },
    {
        "id": "acuvera",
        "card_file": "project_acuvera.svg",
        "name": "Acuvera",
        "repo_full_name": "srushtik26/Acuvera",
        "category": "HEALTHCARE AI · HACKATHON WINNER",
        "badge": "VIT CESA-VIT WINNER",
        "tagline": "Emergency Department Triage & Workload-Aware Allocation Platform",
        "problem": "6-engine clinical decision-support platform reducing ED triage bottlenecks with deterministic scoring, offline PWA sync, Hinglish voice dictation & LLM scribing.",
        "stack": ["React", "Django", "PostgreSQL", "Groq LLM", "PWA"],
        "github": "https://github.com/srushtik26/Acuvera",
        "demo": "",
        "accent": "pink",
    },
    {
        "id": "wolftor",
        "card_file": "project_wolftor.svg",
        "name": "Wolftor",
        "repo_full_name": "Sparky17561/CodeCrusaders_OpenInnovation",
        "category": "EDTECH AI · 1ST PLACE",
        "badge": "HACKAURA 2025 · 1ST",
        "tagline": "AI STEM Tutor Turning Equations into Visual Explanations",
        "problem": "Transforms abstract math & science problems into interactive step-by-step animated visualizations powered by Wolfram Engine, Manim, and FastAPI.",
        "stack": ["React", "Python", "FastAPI", "Wolfram", "Manim"],
        "github": "https://github.com/Sparky17561/CodeCrusaders_OpenInnovation",
        "demo": "https://wolftor.vercel.app/",
        "accent": "purple",
    },
    {
        "id": "skillsync",
        "card_file": "project_skillsync.svg",
        "name": "SkillSync",
        "repo_full_name": "srushtik26/SkillSync-Peer-Skill-Exchange-Platform",
        "category": "FULL-STACK · REAL-TIME",
        "badge": "WEBRTC · SOCKET.IO",
        "tagline": "Peer-to-Peer Skill Exchange Platform with Live Video & Matching",
        "problem": "Connects learners to swap teach/learn skills through compatibility matching, JWT auth, instant Socket.IO messaging, and peer-to-peer WebRTC video calls.",
        "stack": ["React", "Node.js", "Express", "MongoDB", "WebRTC"],
        "github": "https://github.com/srushtik26/SkillSync-Peer-Skill-Exchange-Platform",
        "demo": "",
        "accent": "lavender",
    },
    {
        "id": "support_agent",
        "card_file": "project_support_agent.svg",
        "name": "AI Support Agent",
        "repo_full_name": "srushtik26/Customer-Support-Agent-n8n-",
        "category": "AGENTIC AI · AUTOMATION",
        "badge": "RAG · PINECONE · N8N",
        "tagline": "Email-First RAG Customer Support Automation Workflow",
        "problem": "Classifies inbound Gmail support threads, retrieves grounded knowledge from Pinecone via OpenAI embeddings, and dispatches verified contextual replies.",
        "stack": ["n8n", "RAG", "Pinecone", "OpenAI", "Docker"],
        "github": "https://github.com/srushtik26/Customer-Support-Agent-n8n-",
        "demo": "",
        "accent": "purple",
    },
]

VERIFIED_ACHIEVEMENTS = [
    {
        "placement": "1st Place",
        "event": "HackAura 2025",
        "project": "Wolftor · AI STEM Tutor",
        "detail": "24-hour hackathon winner for AI-powered equation-to-animation learning",
        "tag": "HA 2025",
        "accent": "pink",
    },
    {
        "placement": "Gold Trophy",
        "event": "QCFI 2024",
        "project": "SHIVA · Voice Task Assistant",
        "detail": "National quality & innovation recognition for Python voice automation",
        "tag": "QCFI 2024",
        "accent": "lavender",
    },
    {
        "placement": "Winner",
        "event": "HackFest Innov8 TMRW 2026",
        "project": "Innovation & Technical Excellence",
        "detail": "Recognized for end-to-end product engineering and technical execution",
        "tag": "INNOV8 2026",
        "accent": "purple",
    },
    {
        "placement": "Winner",
        "event": "VIT CESA-VIT Hackathon",
        "project": "Acuvera · AI ED Triage",
        "detail": "Awarded top prize for 6-engine Emergency Department triage platform",
        "tag": "CESA-VIT",
        "accent": "pink",
    },
]

VERIFIED_TECH_STACK = [
    {"category": "Languages", "items": ["Java", "Python", "JavaScript", "TypeScript", "SQL"]},
    {"category": "Backend", "items": ["Spring Boot", "Django", "FastAPI", "Node.js", "REST APIs"]},
    {"category": "AI & ML", "items": ["LLMs", "Gemini AI", "RAG", "AI Agents", "NLP", "Prompt Eng."]},
    {"category": "Frontend", "items": ["React", "HTML", "CSS", "Tailwind CSS"]},
    {"category": "Databases", "items": ["PostgreSQL", "MySQL", "SQLite", "MongoDB", "Pinecone"]},
    {"category": "Tools & Ops", "items": ["Git", "GitHub Actions", "Docker", "n8n", "Power BI"]},
]


def _enrich_from_github(projects: list[dict], token: str | None) -> None:
    """Optionally attach live star/language metadata from GitHub API without fabricating values."""
    for proj in projects:
        repo = proj.get("repo_full_name")
        if not repo:
            continue
        url = f"https://api.github.com/repos/{repo}"
        headers = {"User-Agent": "srushtik26-profile-readme-generator/1.0"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                meta = json.loads(resp.read().decode("utf-8", errors="replace"))
            proj["stars"] = int(meta.get("stargazers_count", 0))
            proj["language"] = meta.get("language") or ""
            proj["updated_at"] = (meta.get("updated_at") or "")[:10]
        except (urllib.error.URLError, ValueError, KeyError) as exc:
            logger.debug("Skipping live enrichment for %s: %s", repo, exc)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate curated verified project data JSON.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--offline", action="store_true", help="Skip GitHub API enrichment")
    args = parser.parse_args()

    projects = [dict(p) for p in VERIFIED_PROJECTS]
    if not args.offline:
        _enrich_from_github(projects, os.environ.get("GITHUB_TOKEN"))

    payload = {
        "profile": {
            "name": "Srushti Kadam",
            "handle": "srushtik26",
            "positioning": "AI Engineer | Software Developer | FinTech Builder",
            "tagline": "Building intelligent products that turn complex ideas into real-world solutions.",
            "portfolio": "https://srushti26.vercel.app/",
            "github": "https://github.com/srushtik26",
            "linkedin": "https://www.linkedin.com/in/srushti-kadam-838685259/",
            "leetcode": "https://leetcode.com/u/Srushtikadam26/",
            "email": "srushtikadam26.sk@gmail.com",
        },
        "projects": projects,
        "achievements": VERIFIED_ACHIEVEMENTS,
        "tech_stack": VERIFIED_TECH_STACK,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.info("Wrote %d projects and %d achievements to %s", len(projects), len(VERIFIED_ACHIEVEMENTS), args.output)


if __name__ == "__main__":
    main()
