#!/usr/bin/env bash
set -eu
command -v gh >/dev/null || { echo 'Install GitHub CLI (gh) first.'; exit 1; }
gh auth status --hostname github.com
case "${1:-bash}" in
 bash) rc="$HOME/.bashrc";;
 zsh) rc="$HOME/.zshrc";;
 *) echo 'Use bash scripts/enable-room.sh bash or bash scripts/enable-room.sh zsh'; exit 1;;
esac
mkdir -p "$HOME/.config/hardik-room"
cp "$(dirname "$0")/git-room.sh" "$HOME/.config/hardik-room/git-room.sh"
line='[ ! -f "$HOME/.config/hardik-room/git-room.sh" ] || . "$HOME/.config/hardik-room/git-room.sh"'
grep -Fxq "$line" "$rc" 2>/dev/null || printf '\n%s\n' "$line" >> "$rc"
echo 'Open a new terminal to enable publishing Git subcommand names.'
