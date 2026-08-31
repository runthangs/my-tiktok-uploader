#!/usr/bin/env python3
"""TikTok uploader using Playwright. Runs in GitHub Actions (plenty of RAM)."""
import os
import sys
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

async def upload(video_path: Path, caption: str):
    session_id = os.environ.get('TIKTOK_SESSIONID')
    session_id_ss = os.environ.get('TIKTOK_SESSIONID_SS', session_id)

    if not session_id:
        print('[TikTok] ERROR: TIKTOK_SESSIONID not set')
        return False

    print(f'[TikTok] Uploading {video_path.name} ({video_path.stat().st_size} bytes)')

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={'width': 1440, 'height': 900})
        await context.add_cookies([
            {'name': 'sessionid', 'value': session_id, 'domain': '.tiktok.com', 'path': '/'},
            {'name': 'sessionid_ss', 'value': session_id_ss, 'domain': '.tiktok.com', 'path': '/'},
        ])
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)

        publish_confirmed = [False]
        async def on_response(resp):
            if resp.request.method == 'POST' and any(k in resp.url for k in ['publish', 'commit', 'item/create']):
                try:
                    if resp.status == 200:
                        t = await resp.text()
                        if 'status_code' in t and ('0' in t or 'success' in t.lower()):
                            publish_confirmed[0] = True
                except: pass
        page.on('response', on_response)

        try:
            print('[TikTok] Navigating to TikTok Studio upload...')
            await page.goto('https://www.tiktok.com/tiktokstudio/upload?lang=en', wait_until='domcontentloaded', timeout=60000)
            await asyncio.sleep(8)

            # Cookie consent
            try:
                btn = page.locator('button:has-text("Allow all"), button:has-text("Decline")').first
                if await btn.count() > 0 and await btn.is_visible():
                    await btn.click(force=True)
                    await asyncio.sleep(2)
            except: pass

            # Find file input
            fi = page.locator('input[type="file"]')
            c = await fi.count()
            print(f'[TikTok] File inputs: {c}')

            if c == 0:
                ub = page.locator('div:has-text("Select file"), button:has-text("Select file")')
                if await ub.count() > 0:
                    await ub.first.click()
                    await asyncio.sleep(3)
                    fi = page.locator('input[type="file"]')
                    c = await fi.count()
                    print(f'[TikTok] After click: {c}')

            if c > 0:
                await fi.first.set_input_files(str(video_path))
                print('[TikTok] File selected, waiting for processing...')
                await asyncio.sleep(15)

                # Set caption
                for sel in ['div[contenteditable="true"]', 'div[data-placeholder*="caption"]', 'div[data-placeholder*="Caption"]']:
                    el = page.locator(sel)
                    if await el.count() > 0:
                        await el.first.click()
                        await el.first.fill('')
                        await el.first.type(caption[:2200], delay=30)
                        print(f'[TikTok] Caption set via {sel}')
                        break

                await asyncio.sleep(3)

                # Post
                post = page.locator('button:has-text("Post"), button:has-text("Publish")')
                if await post.count() > 0:
                    await post.first.click()
                    print('[TikTok] Post clicked, waiting...')
                    await asyncio.sleep(20)
                    if publish_confirmed[0]:
                        print('[TikTok] SUCCESS - publish confirmed')
                    else:
                        print('[TikTok] Submitted (no network confirm)')
                    await browser.close()
                    return True
                else:
                    print('[TikTok] No Post button found')
                    await page.screenshot(path='debug.png')
            else:
                print('[TikTok] No file input found')
                await page.screenshot(path='debug.png')

        except Exception as e:
            print(f'[TikTok] Error: {e}')
            try: await page.screenshot(path='error.png')
            except: pass
        finally:
            await browser.close()
    return False

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('Usage: upload_tiktok.py <video_path> <caption>')
        sys.exit(1)
    ok = asyncio.run(upload(Path(sys.argv[1]), sys.argv[2]))
    sys.exit(0 if ok else 1)
