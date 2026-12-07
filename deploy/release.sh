#!/usr/bin/env bash
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
state=${LACREI_STATE_DIR:-"$root/deploy/state"}
action=${1:-}
environment=${2:-}
version=${3:-}

if [[ $environment != staging && $environment != production ]]; then
    echo "Usage: bash deploy/release.sh {stage|promote|rollback} {staging|production} [commit SHA]" >&2
    exit 2
fi

umask 077
mkdir -p "$state"
lock="$state/release.lock"
if ! mkdir "$lock" 2>/dev/null; then
    echo "A release already holds $lock." >&2
    exit 1
fi
trap 'rmdir "$lock"' EXIT

record="$state/$environment.release"
env_file="$state/$environment.env"
test -f "$env_file"
if command -v cygpath >/dev/null 2>&1; then
    env_file=$(cygpath -m "$env_file")
fi

export LACREI_ENV_FILE="$env_file"
export LACREI_ENVIRONMENT="$environment"
compose=(docker compose -p "lacrei-$environment" -f "$root/deploy/compose.yaml")
current=
previous=
if [[ -f $record ]]; then
    { read -r current; read -r previous; } < "$record"
fi

resolve_image() {
    docker image inspect --format '{{.Id}}' "$1"
}

assert_image() {
    [[ $1 =~ ^sha256:[0-9a-f]{64}$ ]] && resolve_image "$1" >/dev/null
}

activate() {
    local image=$1
    local migration=$2
    LACREI_IMAGE=$image "${compose[@]}" up -d --wait db || return
    if [[ $migration == migrate ]]; then
        LACREI_IMAGE=$image "${compose[@]}" run --rm --no-deps api python manage.py migrate --noinput || return
    fi
    LACREI_IMAGE=$image "${compose[@]}" up -d --wait --wait-timeout 120 --no-deps api || return
    LACREI_IMAGE=$image "${compose[@]}" exec -T api python deploy/smoke.py
}

case "$action:$environment" in
    stage:staging)
        [[ $version =~ ^[0-9a-f]{40}$ ]]
        candidate=$(resolve_image "lacrei-health-api:$version")
        migration=migrate
        ;;
    promote:production)
        [[ $version =~ ^[0-9a-f]{40}$ ]]
        candidate=$(resolve_image "lacrei-health-api:$version")
        IFS= read -r staged < "$state/staging.release"
        [[ $staged == "$candidate" ]] || { echo "Image is not current in staging." >&2; exit 1; }
        migration=migrate
        ;;
    rollback:staging|rollback:production)
        candidate=$previous
        migration=skip
        ;;
    *)
        echo "Operation does not match the requested environment." >&2
        exit 2
        ;;
esac

assert_image "$candidate" || { echo "No valid local image for this release." >&2; exit 1; }
if ! docker network inspect "lacrei-edge-$environment" >/dev/null 2>&1; then
    docker network create "lacrei-edge-$environment" >/dev/null
fi

if ! activate "$candidate" "$migration"; then
    echo "Release failed for $environment ($candidate)." >&2
    if [[ -n $current && $current != "$candidate" ]] && assert_image "$current"; then
        activate "$current" skip || { echo "Recovery failed for $environment." >&2; exit 1; }
        echo "Restored $environment ($current)."
    fi
    exit 1
fi

if [[ $candidate != "$current" ]]; then
    printf '%s\n%s\n' "$candidate" "$current" > "$record.tmp"
    mv -f "$record.tmp" "$record"
fi
echo "$environment current=$candidate"
