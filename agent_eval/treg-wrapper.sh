#!/usr/bin/env bash
# Per-run treg CLI for the agent eval: points at the local server, logs argv to $RUN_LOG and tags
# every `call` with an X-Test-Run header so the mock's calls.log attributes it to this run.
RUN_ID="__RUN_ID__"; RUN_LOG="__RUN_LOG__"; RUN_HOME="__RUN_HOME__"
printf '%s\t%s\n' "$(date -u +%H:%M:%S)" "$*" >> "$RUN_LOG"
args=(); injected=0
for a in "$@"; do
  args+=("$a")
  if [ $injected = 0 ] && [ "$a" = call ]; then args+=(--header "X-Test-Run: $RUN_ID"); injected=1; fi
done
unset UV_NATIVE_TLS
HOME="$RUN_HOME" exec uv run --quiet --project /home/user/treg treg "${args[@]}"
