#!/bin/bash
# Trigger TikTok upload via GitHub Actions
# Usage: trigger_upload.sh <video_file> <caption> [notify_url]
#
# Prerequisites:
#   - gh CLI authenticated (gh auth login)
#   - TIKTOK_SESSIONID and TIKTOK_SESSIONID_SS in repo secrets
#   - Video file path as argument

set -euo pipefail

VIDEO_FILE="${1:?Usage: trigger_upload.sh <video_file> <caption> [notify_url]}"
CAPTION="${2:?Usage: trigger_upload.sh <video_file> <caption> [notify_url]}"
NOTIFY_URL="${3:-}"
REPO="${GITHUB_REPO:-kc/my-tiktok-uploader}"

if [ ! -f "" ]; then
    echo "ERROR: File not found: "
    exit 1
fi

echo "[upload] Uploading video to temp hosting..."
VIDEO_URL=
echo "[upload] Video URL: "

echo "[upload] Triggering GHA workflow..."
if [ -n "" ]; then
    gh workflow run upload.yml --repo ""         -f video_url=""         -f caption=""         -f notify_url=""
else
    gh workflow run upload.yml --repo ""         -f video_url=""         -f caption=""
fi

echo "[upload] Workflow triggered. Check: gh run list --repo  --limit 1"
