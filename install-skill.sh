#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="maps-instagram-lead-prospector"

echo "Instalando skill '$SKILL_NAME' a partir de: $REPO_DIR"

# 1. Antigravity / Codex / Open Agent Skills (~/.agents/skills)
mkdir -p "$HOME/.agents/skills"
ln -sfn "$REPO_DIR" "$HOME/.agents/skills/$SKILL_NAME"
echo "  [OK] Antigravity / Codex / Agent Skills: $HOME/.agents/skills/$SKILL_NAME -> $REPO_DIR"

# 2. Claude Code (~/.claude/skills)
mkdir -p "$HOME/.claude/skills"
ln -sfn "$REPO_DIR" "$HOME/.claude/skills/$SKILL_NAME"
echo "  [OK] Claude Code:                        $HOME/.claude/skills/$SKILL_NAME -> $REPO_DIR"

echo ""
echo "Requisitos: Python 3.8+ (apenas biblioteca padrão, sem dependências externas) e Google Chrome com depuração remota."
echo "Pronto! A skill '$SKILL_NAME' já está disponível para o agente."
