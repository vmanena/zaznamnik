"""Local end-to-end checks with generated media. No real tab or microphone."""
import json
import os
import subprocess
import threading
import wave
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright, expect

# Replace only the share picker and its source. Use real browser encoders and OPFS.
SOURCE = """
if (navigator.mediaDevices) navigator.mediaDevices.getDisplayMedia = async () => {
  const canvas = document.createElement('canvas');
  const paint = canvas.getContext('2d');
  const timer = setInterval(() => paint.fillRect(0, 0, 20, 20), 50);
  const stream = canvas.captureStream(10);
  const [video] = stream.getVideoTracks();
  video.getSettings = () => ({displaySurface:'browser'});
  const audio = new AudioContext();
  const dest = audio.createMediaStreamDestination();
  const tone = audio.createOscillator();
  tone.connect(dest);
  tone.start();
  stream.addTrack(dest.stream.getAudioTracks()[0]);
  return stream;
};
"""


def download(page, selector, target):
    with page.expect_download(timeout=20000) as event:
        page.locator(selector).click()
    event.value.save_as(target)
    assert target.stat().st_size > 1000, target


def check_media(path, video=False):
    data = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=codec_name",
        "-of", "json", str(path)
    ])
    codecs = sorted(s["codec_name"] for s in json.loads(data)["streams"])
    assert codecs == (["opus", "vp8"] if video else ["opus"]), codecs
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(path),
                    "-f", "null", "-"], check=True)


def record(page, folder, mode):
    page.locator("#formats label").nth(int(mode == "video")).click()
    if page.locator("#limit").is_visible():
        page.fill("#limit", "0")
    if mode == "video":
        expect(page.locator("#compactChoice")).to_be_hidden()
    else:
        page.locator("#compact").set_checked(mode == "compact")
        expect(page.locator("#estimate")).to_contain_text(
            "14 MB" if mode == "compact" else "43 MB"
        )
    if not page.locator("#limit").is_visible():
        page.locator("summary").first.click()
    page.fill("#limit", "0.03")
    webm = folder / (mode + ".webm")
    download(page, "#start", webm)
    check_media(webm, mode == "video")
    wav = webm.with_suffix(".wav")
    download(page, "#wav", wav)
    with wave.open(str(wav)) as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (16000, 1, 2)
        assert f.getnframes() > 8000 and any(f.readframes(f.getnframes()))
    print("OK WebM + WAV", mode, flush=True)


def run(browser, url, folder):
    ctx = browser.new_context()
    errors = []
    ctx.on("page", lambda page: page.on("pageerror", lambda err: errors.append(str(err))))
    ctx.add_init_script(SOURCE)
    page = ctx.new_page()
    page.goto(url)
    expect(page.locator("h1")).to_have_text("Záznamník")
    expect(page.locator("header a")).to_have_attribute("href", "./jak-to-funguje/")
    logo = page.get_by_role("button", name="Záznamník", exact=True)
    logo.click()
    expect(page.locator(".logo-layer")).to_be_visible()
    expect(page.locator(".logo-layer")).to_have_count(0)
    page.emulate_media(reduced_motion="reduce")
    logo.press("Enter")
    expect(page.locator(".logo-layer")).to_have_text("Maník")
    expect(page.locator(".logo-layer")).to_have_count(0)
    expect(logo).to_have_text("Záznamník")
    page.evaluate("async () => { await navigator.serviceWorker.ready }")
    expect(page.locator("#result textarea")).to_have_count(0)
    for mode in ("audio", "compact", "video"):
        record(page, folder, mode)
    assert (folder / "compact.webm").stat().st_size < (folder / "audio.webm").stat().st_size
    standalone = folder / "offline.html"
    download(page, "#offline", standalone)

    # Use an isolated origin store so an older recording cannot pass recovery.
    recovery = browser.new_context()
    recovery.on("page", lambda page: page.on("pageerror", lambda err: errors.append(str(err))))
    recovery.add_init_script(SOURCE)
    live = recovery.new_page()
    live.goto(url)
    live.locator("summary").first.click()
    live.check("#auto")
    live.click("#start")
    expect(live.locator("#sync")).to_contain_text("Uloženo", timeout=20000)
    live.close()
    restored = recovery.new_page()
    restored.goto(url)
    restored.get_by_role("button", name="Otevřít záznam").click(timeout=10000)
    recovered = folder / "recovered.webm"
    download(restored, "#download", recovered)
    check_media(recovered)
    recovery.close()
    print("OK obnova přerušeného záznamu", flush=True)

    ctx.set_offline(True)
    page.reload()
    expect(page.locator("#start")).to_be_enabled()
    assert page.evaluate("typeof show") == "function"
    expect(page.locator("#wav")).to_have_count(1)
    page.goto(url + "jak-to-funguje/")
    expect(page.locator("h1")).to_have_text("Jak to funguje?")
    page.locator("img.diagram").evaluate("(image) => image.decode()")
    page.locator("footer img").evaluate("(image) => image.decode()")
    page.goto(standalone.as_uri())
    badge = page.locator("footer img")
    assert badge.get_attribute("src").startswith("data:image/svg+xml,")
    badge.evaluate("(image) => image.decode()")
    expect(page.locator("#offline")).to_be_hidden()
    record(page, folder, "audio")
    assert not errors, errors
    for selector in ("#header-help", "#help"):
        expect(page.locator(selector)).to_have_attribute(
            "href", "https://zaznamnik.manena.info/jak-to-funguje/"
        )
    print("OK PWA a samostatný soubor offline")


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory="public")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, TemporaryDirectory() as tmp:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            run(browser, f"http://127.0.0.1:{server.server_port}/", Path(tmp))
            browser.close()
