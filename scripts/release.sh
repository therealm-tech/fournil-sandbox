#!/usr/bin/env bash
# Bumps the version, commits, tags, then asks before pushing.
set -euo pipefail

usage() {
    cat <<'USAGE'
usage: scripts/release.sh app (<version> | --major | --minor | --patch) [--dry-run]

examples:
  scripts/release.sh app 1.4.0
  scripts/release.sh app 1.4.0-rc1
  scripts/release.sh app --minor --dry-run
USAGE
}

die() {
    printf 'error: %s\n' "$1" >&2
    exit 1
}

die_usage() {
    usage >&2
    die "$1"
}

semver='^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?$'
artefact=''
target=''
dry_run=false

for arg in "$@"; do
    case "$arg" in
        -h | --help)
            usage
            exit 0
            ;;
        --dry-run) dry_run=true ;;
        *)
            if [ -z "$artefact" ]; then
                artefact="$arg"
            elif [ -z "$target" ]; then
                target="$arg"
            else
                die_usage "unexpected argument: ${arg}"
            fi
            ;;
    esac
done

[ "$artefact" = app ] || die_usage "the first argument must be 'app'"
[ -n "$target" ] || die_usage "give a version or a bump flag"

cd "$(git rev-parse --show-toplevel)"
current="$(uv version --short --frozen)"

case "$target" in
    --major | --minor | --patch)
        # uv rewrites prereleases the PEP 440 way (1.5.0-rc1 -> 1.5.0rc1).
        [[ "$current" =~ ^([0-9]+)\.([0-9]+)\.([0-9]+)$ ]] ||
            die "cannot bump the prerelease ${current}: give the version explicitly"
        major="${BASH_REMATCH[1]}"
        minor="${BASH_REMATCH[2]}"
        patch="${BASH_REMATCH[3]}"
        case "$target" in
            --major) version="$((major + 1)).0.0" ;;
            --minor) version="${major}.$((minor + 1)).0" ;;
            --patch) version="${major}.${minor}.$((patch + 1))" ;;
        esac
        ;;
    *)
        [[ "$target" =~ $semver ]] || die_usage "not a semver version: ${target}"
        version="$target"
        ;;
esac

tag="v${version}"
branch="$(git symbolic-ref --short HEAD)" || die "HEAD is detached"

[ -z "$(git status --porcelain)" ] || die "the working tree is not clean: commit or stash first"
git fetch --quiet --tags origin
default="$(git symbolic-ref --short refs/remotes/origin/HEAD)" ||
    die "unknown default branch: run 'git remote set-head origin --auto'"
[ "$branch" = "${default#origin/}" ] || die "switch to ${default#origin/} first"
[ "$(git rev-list --count "HEAD..origin/${branch}")" -eq 0 ] ||
    die "${branch} is behind origin: pull first"
if git rev-parse --quiet --verify "refs/tags/${tag}" >/dev/null; then
    die "tag ${tag} already exists"
fi

printf 'app: %s -> %s, commit "release %s", tag %s\n' "$current" "$version" "$version" "$tag"
if "$dry_run"; then
    exit 0
fi

uv version --no-sync "$version" >/dev/null
git add pyproject.toml uv.lock
git commit --quiet --message "release ${version}"
git tag --annotate "$tag" --message "$tag"

reply=''
if [ -t 0 ]; then
    printf 'push %s and %s to origin? this publishes the release. [y/N] ' "$branch" "$tag"
    read -r reply
fi
case "$reply" in
    y | Y) git push --atomic origin "$branch" "$tag" ;;
    *) printf 'not pushed; to push later: git push --atomic origin %s %s\n' "$branch" "$tag" ;;
esac
