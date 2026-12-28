#!/bin/bash
# Ask the person before a command brings Safari to the front (#246).
#
# safari-browser works behind what the person is doing. Three flags change that: --foreground, --native and --allow-hid.
# An agent can add them on its own, so this PreToolUse hook answers "ask" for a call that has one, and says nothing for
# every other call. Where nobody can answer, Claude Code does not run the call and gives the agent the reason.
#
# hooks.json decides when this runs, with a condition that Claude Code reads with its own parser of commands:
#   name  Bash(safari-browser *)    one of the commands of the call is safari-browser
#   path  Bash(*/safari-browser *)  it is called by its path
#   mcp   a tool of the server `safari-browser mcp` that has such a flag
# Claude Code also runs this for a command that it cannot take apart, and `path` for each one with a $VARIABLE. So this
# script looks for the program itself, followed by a subcommand that has such a flag. A name after a backtick is prose:
# messages of commits have it.
export LC_ALL=C
input=$(cat)

if [[ "${1}" == mcp ]]; then
    # In a text of the input every quote has a backslash, so these are the options themselves.
    has() { grep -qE "[{,][[:space:]]*\"${1}\"[[:space:]]*:[[:space:]]*true" <<< "$input"; }
else
    # The command only, not its description or the directory. A line end and a tab are written \n and \t.
    command=$(sed -nE 's/.*"command"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)".*/\1/p' <<< "$input" | sed -E 's/\\[nt]/ /g')
    before='(^|[[:space:];&|(){}])'
    [[ "${1}" == path ]] && before=/
    grep -qE "$before"'safari-browser(\\"|'\'')?([[:space:]]+--pacing[^[:space:]]*([[:space:]]+[^-[:space:]][^[:space:]]*)?)*[[:space:]]+(upload|pdf|open|tab)[[:space:]]' <<< "$command" || exit 0
    has() { grep -qE "(^|[^[:alnum:]_-])--${1}(\$|[^[:alnum:]_=-])" <<< "$command"; }
fi

what=""
# Only these fixed texts go into the answer, so it is always valid JSON.
has foreground && what+=" --foreground raises its window and brings Safari to the front."
has native && what+=" --native opens a file dialog, with Safari in front, and uses the keyboard."
has allow-hid && what+=" --allow-hid brings Safari to the front and uses the keyboard."
[[ -n "$what" ]] || exit 0

printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"%s"}}\n' \
    "This safari-browser command takes the screen from the person:$what Allow it only when you are not typing. Claude: when this was not allowed, do it without the flag, or say why it is needed and wait."
