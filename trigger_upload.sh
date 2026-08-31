#!/bin/bash
# Trigger TikTok upload via GitHub Actions
# Usage: trigger_upload.sh <video_file> <caption>
#
# Prerequisites:
#   - gh CLI authenticated (gh auth login)
#   - TIKTOK_SESSIONID in repo secrets
#   - Video file path as argument

set -euo pipefail

VIDEO_FILE="${1:?Usage: trigger_upload.sh <video_file> <caption>}"
CAPTION="${2:?Usage: trigger_upload.sh <video_file> <caption>}"
REPO="${GITHUB_REPO:-runthangs/public-tiktok-uploader}"

if [ ! -f "$VIDEO_FILE" ]; then
    echo "ERROR: File not found: $VIDEO_FILE"
    exit 1
fi

BASENAME=$(basename "$VIDEO_FILE")
RELEASE_TAG="upload-$(date +%s)"

echo "[upload] Creating GitHub release..."
gh release create "$RELEASE_TAG" "$VIDEO_FILE" --repo "$REPO" --title "Upload $BASENAME" 2>&1

echo "[upload] Getting download URL..."
VIDEO_URL=$(gh api "repos/$REPO/releases/tags/$RELEASE_TAG" --jq ".assets[0].browser_download_url")

echo "[upload] Triggering GHA workflow..."
gh workflow run upload.yml --repo "$REPO" \
    -f video_url="$VIDEO_URL" \
    -f caption="$CAPTION"

echo "[upload] Workflow triggered. Check: gh run list --repo $REPO --limit 1"
