#!/usr/bin/env bash
# Compare one versioned MIM draft or public release with its validated local build.
# Inputs: release tag, approved main SHA, validated package, fresh download path, state.
# Output: downloaded assets retained in that path. December SSSOM release, 2026-12-11.
set -euo pipefail

if [[ $# != 5 ]]; then
    echo "Usage: bash $0 TAG APPROVED_MAIN PACKAGE NEW_DIRECTORY draft|public" >&2
    exit 2
fi
tag=$1
commit=$2
package=$3
destination=$4
state=$5
repo=CultureBotAI/MediaIngredientMech
[[ $tag =~ ^mim-sssom-[0-9]{4}-[0-9]{2}-[0-9]{2}$ && $commit =~ ^[0-9a-f]{40}$ ]]
case "$state" in
    draft) draft=true ;;
    public) draft=false ;;
    *) echo "Expected draft or public" >&2; exit 2 ;;
esac
[[ -d $package && -s $package/SHA256SUMS && -s $package/mim-reviewed-sssom.tar.gz ]]
grep -Fx "Producer commit: \`$commit\`." "$package/README.md" >/dev/null

# Resolve the tag itself. A release's targetCommitish can be a moving branch.
verify_remote() {
    local resolved metadata
    resolved=$(gh api "repos/$repo/commits/refs%2Ftags%2F$tag" --jq .sha)
    [[ $resolved == "$commit" ]] || { echo "Release tag points to $resolved" >&2; return 1; }
    metadata=$(gh release view "$tag" --repo "$repo" --json databaseId,tagName,isDraft,isPrerelease)
    jq -er --arg tag "$tag" --argjson draft "$draft" \
        'select(.tagName == $tag and .isDraft == $draft and .isPrerelease == false) | .databaseId' \
        <<<"$metadata"
}

release_id=$(verify_remote)
mkdir -- "$destination"
gh release download "$tag" --repo "$repo" --dir "$destination"
diff -qr "$package" "$destination"
after_id=$(verify_remote)
[[ $after_id == "$release_id" ]] || { echo "Release identity changed during download" >&2; exit 1; }
echo "Verified $state release $tag at $commit (GitHub release $release_id)"
