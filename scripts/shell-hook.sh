#!/usr/bin/env bash
# Goldfish shell prompt hook for bash and zsh.
# Adds a compact "goldfish" context marker to your terminal prompt
# showing the current repo/branch when inside a tracked project.

_goldfish_prompt() {
  if command -v goldfish >/dev/null 2>&1; then
    goldfish prompt 2>/dev/null || printf "goldfish"
  else
    printf "goldfish"
  fi
}

if [ -n "${ZSH_VERSION:-}" ]; then
  setopt PROMPT_SUBST
  if [[ "$PROMPT" != *"_goldfish_prompt"* ]]; then
    PROMPT='[$(_goldfish_prompt)] '"$PROMPT"
  fi
elif [ -n "${BASH_VERSION:-}" ]; then
  if [[ "$PS1" != *"_goldfish_prompt"* ]]; then
    PS1='[$(_goldfish_prompt)] '"$PS1"
  fi
fi
