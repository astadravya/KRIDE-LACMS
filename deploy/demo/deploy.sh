#!/usr/bin/env bash
# Runs on the demo server as the `deploy` user, called by deploy-demo.yml.
# Reads KEY=value settings from stdin (so secrets never appear in `ps` or
# shell history), writes them to a private .env, then updates the stack.
set -euo pipefail
cd "$(dirname "$0")"

declare -A cfg
while IFS='=' read -r key value; do
  [[ -n "$key" ]] && cfg["$key"]="$value"
done

umask 077
cat > .env <<ENV
LACMS_IMAGE=${cfg[LACMS_IMAGE]}
LACMS_DOMAIN=${cfg[LACMS_DOMAIN]}
POSTGRES_PASSWORD=${cfg[POSTGRES_PASSWORD]}
LACMS_SECRET_KEY=${cfg[LACMS_SECRET_KEY]}
ENV

compose=(docker compose -f compose.yaml -f compose.demo.yaml)

# Pull with the short-lived workflow token, then forget it.
printf '%s' "${cfg[GH_TOKEN]}" | docker login ghcr.io -u "${cfg[GH_ACTOR]}" --password-stdin
trap 'docker logout ghcr.io >/dev/null 2>&1 || true' EXIT
"${compose[@]}" pull --quiet app
"${compose[@]}" up -d --wait --wait-timeout 180 --remove-orphans

# First deploy only: create the demo admin. Does nothing if it already exists.
# The password goes through the environment, not the command line.
LACMS_NEW_USER_PASSWORD="${cfg[LACMS_ADMIN_PASSWORD]}" \
  "${compose[@]}" exec -T -e LACMS_NEW_USER_PASSWORD app \
  lacms create-user --username admin --full-name "Demo Administrator" --role admin

# Keep the disk small: drop images no longer used.
docker image prune -af --filter "until=168h" >/dev/null
echo "Deployed ${cfg[LACMS_IMAGE]}"
