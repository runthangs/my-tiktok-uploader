# TikTok GHA Uploader

Public GitHub Actions workflow for uploading videos to TikTok.
Runs on GHA Ubuntu runners (unlimited minutes for public repos).

## Architecture

The VM (498MB, too small for Chromium) triggers a GitHub Actions workflow
that runs on a full Ubuntu runner (2GB+ RAM) with Playwright + Chromium
to upload the video via TikTok Studio.

VM triggers via gh CLI -> GHA runner downloads video -> Playwright uploads

## Setup

1. Create the repo (public, for unlimited GHA minutes)
2. Add GitHub Actions secrets (Settings -> Secrets -> Actions):
   - TIKTOK_SESSIONID: your TikTok session cookie
   - TIKTOK_SESSIONID_SS: same value
3. Authenticate gh CLI on the VM: gh auth login

## Usage

./trigger_upload.sh /path/to/video.mp4 caption text here
gh run list --repo kc/my-tiktok-uploader --limit 1

## Security

- TikTok credentials in GitHub Actions secrets only, never in code
- No PII in git history
- Video uploaded to 0x0.st (auto-deletes after 1 hour)
- Workflow only runs via workflow_dispatch (manual trigger)

## Files

- .github/workflows/upload.yml: GHA workflow
- upload_tiktok.py: Playwright uploader (runs in GHA)
- trigger_upload.sh: VM trigger script
- .gitignore: excludes video files and env files
