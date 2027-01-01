# Source from interactive Bash or Zsh after configuring GitHub CLI.
git() {
    local room_rc=0 room_cmd="" room_arg room_skip=0
    command git "$@" || room_rc=$?
    if [ "${ROOM_PAUSED:-0}" = 1 ]; then return "$room_rc"; fi
    for room_arg in "$@"; do
        if [ "$room_skip" = 1 ]; then room_skip=0; continue; fi
        case "$room_arg" in
            -C|-c|--git-dir|--work-tree|--namespace|--config-env) room_skip=1 ;;
            -*) continue ;;
            add|am|apply|archive|bisect|blame|branch|bundle|checkout|cherry-pick|clean|clone|commit|config|describe|diff|fetch|format-patch|gc|grep|init|log|merge|mv|pull|push|rebase|reflog|remote|reset|restore|revert|rm|show|stash|status|submodule|switch|tag|worktree|rev-parse|ls-files|shortlog|cherry|help|version)
                room_cmd="$room_arg"; break ;;
            *) break ;;
        esac
    done
    if [ -n "$room_cmd" ]; then
        (
            unset GH_DEBUG
            export GH_PROMPT_DISABLED=1
            command gh variable set ROOM_GIT_COMMAND --repo HARDIKSINGH150206/HARDIKSINGH150206 --body "$room_cmd" &&
            command gh workflow run update-workspace.yml --repo HARDIKSINGH150206/HARDIKSINGH150206
        ) </dev/null >/dev/null || printf '%s\n' 'Room sync failed. Check gh auth status and repository permissions.' >&2
    fi
    return "$room_rc"
}
