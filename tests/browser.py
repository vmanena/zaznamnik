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
    page.evaluate("async () => { await navigator.serviceWorker.ready }")
    assert page.input_value("#variant") == "base"
    assert page.evaluate("suspectTranscript('politici' + 'čič'.repeat(20))")
    assert not page.evaluate("suspectTranscript('Vítejte na dnešní přednášce.')")
    for mode in ("audio", "video"):
        record(page, folder, mode)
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
    page.goto(url + "prepis/")
    expect(page.locator("h1")).to_contain_text("Jak funguje přepis")
    page.goto(standalone.as_uri())
    expect(page.locator("#offline")).to_be_hidden()
    record(page, folder, "audio")
    assert not errors, errors
    print("OK PWA a samostatný soubor offline")


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory="public")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, TemporaryDirectory() as tmp:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            run(browser, f"http://127.0.0.1:{server.server_port}/", Path(tmp))
            browser.close()
