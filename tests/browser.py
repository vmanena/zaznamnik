"""Local end-to-end checks with generated media. No real tab or microphone."""
import json
import os
import re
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
  function paintFrame() {
    paint.fillStyle = window.testColor || '#e00000';
    paint.fillRect(0, 0, canvas.width / 2, canvas.height);
    paint.fillStyle = window.testColor || '#0000e0';
    paint.fillRect(canvas.width / 2, 0, canvas.width / 2, canvas.height);
    if (window.testCursor) { paint.fillStyle = 'white'; paint.fillRect(10, 10, 4, 4); }
  }
  // Canvas resizing clears pixels. Repaint in the same task so the mock
  // never intentionally emits an empty frame at a new resolution.
  window.resizeTestSource = (width, height) => {
    canvas.width = width;
    canvas.height = height;
    paintFrame();
  };
  paintFrame();
  const timer = setInterval(paintFrame, 50);
  window.testSource = canvas;
  const stream = canvas.captureStream(10);
  const [video] = stream.getVideoTracks();
  video.getSettings = () => ({displaySurface:'browser'});
  const audio = new AudioContext();
  const dest = audio.createMediaStreamDestination();
  const tone = audio.createOscillator();
  tone.connect(dest);
  tone.start();
  stream.addTrack(dest.stream.getAudioTracks()[0]);
  window.testStream = stream;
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
    else:
        expect(page.locator("#compactChoice")).to_be_hidden()
        page.locator("#options details summary").first.click()
    for control in ("limit", "silence", "auto", "mute", "awake", "disk"):
        expect(page.locator(f"label:has(#{control}) svg")).to_be_visible()
    if mode == "video":
        expect(page.locator("#compactChoice")).to_be_hidden()
    else:
        expect(page.locator("#compactChoice")).to_be_visible()
        expect(page.locator("#compactChoice svg")).to_be_visible()
        page.locator("#compact").set_checked(mode == "compact")
        expect(page.locator("#estimate")).to_contain_text(
            "14 MB" if mode == "compact" else "43 MB"
        )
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


def check_pdf(path, pages, width, height):
    data = path.read_bytes()
    assert data.startswith(b"%PDF-1.4")
    assert re.search(rb"/Type /Pages /Count " + str(pages).encode() + rb" /Kids", data)
    assert len(re.findall(rb"\(\d\d:\d\d:\d\d\) Tj", data)) == pages
    xref = int(re.search(rb"startxref\n(\d+)", data)[1])
    assert data[xref:].startswith(b"xref\n")
    for obj, offset in enumerate(re.findall(rb"(\d{10}) 00000 n ", data[xref:]), 1):
        assert data[int(offset):].startswith(f"{obj} 0 obj".encode())
    jpeg = re.findall(rb"/Subtype /Image /Width (\d+) /Height (\d+).*?/Length (\d+) >>\nstream\n", data)
    assert len(jpeg) == pages
    assert all((int(w), int(h)) == (width, height) for w, h, _ in jpeg), jpeg
    # Verify original JPEGs can decode, and preserve the source pixels.
    pixels = []
    for image in re.finditer(rb"/Subtype /Image /Width (\d+) /Height (\d+).*?/Length (\d+) >>\nstream\n", data):
        payload = data[image.end():image.end() + int(image[3])]
        rgb = subprocess.check_output([
            "ffmpeg", "-v", "error", "-f", "mjpeg", "-i", "pipe:0",
            "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
        ], input=payload)
        assert len(rgb) == width * height * 3
        pixels.append([sum(rgb[i::3]) for i in range(3)])
    return pixels


def snapshot_record(page, folder, offline=False):
    page.locator("#formats label").nth(0).click()
    if not page.locator("#limit").is_visible():
        page.locator("summary").first.click()
    page.fill("#limit", "0")
    page.uncheck("#autoSnapshots")
    page.click("#start")
    expect(page.locator("#snapshot")).to_be_enabled(timeout=15000)
    page.mouse.move(0, 0)
    expect(page.locator("#snapshot")).to_have_css("background-color", "rgb(255, 229, 138)")
    page.click("#snapshot")
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 1")
    page.check("#autoSnapshots")
    page.wait_for_timeout(2300)
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 1")
    page.evaluate("window.testCursor = true")
    page.wait_for_timeout(1800)
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 1")
    page.evaluate("window.testColor = '#00a000'")
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 2", timeout=10000)
    page.wait_for_timeout(2500)
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 2")
    page.uncheck("#autoSnapshots")
    page.evaluate("window.testColor = '#e00000'")
    page.wait_for_timeout(2600)
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 2")
    page.click("#snapshot")
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 3")
    target = folder / ("offline-shots.webm" if offline else "shots.webm")
    download(page, "#stop", target)
    check_media(target)
    expect(page.locator(".snapshot-source")).to_have_count(0)
    expect(page.locator("#snapshotResult")).to_be_visible()
    page.locator("#snapshotReview summary").click()
    thumbs = page.locator("#snapshotGrid img")
    removes = page.locator(".snapshot-remove")
    expect(thumbs).to_have_count(3)
    thumbs.first.evaluate("(image) => image.decode()")
    removed_url = thumbs.nth(1).get_attribute("src")
    removes.nth(1).click()
    expect(thumbs).to_have_count(2)
    expect(page.locator("#snapshotSummary")).to_contain_text("Snímky: 2")
    expect(page.locator("#snapshotUndo")).to_be_visible()
    assert page.evaluate("async url => { try { await fetch(url); return false; } catch { return true; } }", removed_url)
    pdf = target.with_suffix(".pdf")
    download(page, "#snapshotPdf", pdf)
    filtered = check_pdf(pdf, 2, 300, 150)
    # Undo after export restores the same JPEG and its chronological position.
    page.click("#snapshotUndo")
    expect(thumbs).to_have_count(3)
    expect(page.locator("#snapshotUndo")).to_be_hidden()
    assert not page.evaluate("current.pdfExported")
    full = target.with_name(target.stem + "-full.pdf")
    download(page, "#snapshotPdf", full)
    pixels = check_pdf(full, 3, 300, 150)
    assert pixels[1][1] > 4 * max(pixels[1][0], pixels[1][2])
    assert pixels[2][0] > 4 * max(pixels[2][1], pixels[2][2])
    assert filtered == [pixels[0], pixels[2]], "Deleted image leaked into the PDF"
    # No empty PDF can be exported; removing all images does not affect WebM.
    for _ in range(3):
        removes.first.click()
    expect(thumbs).to_have_count(0)
    expect(page.locator("#snapshotPdf")).to_be_disabled()
    expect(page.locator("#snapshotSummary")).to_have_text("Žádné snímky k exportu.")
    page.click("#snapshotUndo")
    expect(thumbs).to_have_count(1)
    expect(page.locator("#snapshotPdf")).to_be_enabled()
    removes.first.click()
    expect(page.locator("#snapshotPdf")).to_be_disabled()
    page.evaluate("window.testColor = null; window.testCursor = false")
    print("OK ruční snímky, detekce změny, potlačení kurzoru, PDF, mazání a obnovení snímků", flush=True)


def crop_rect(page):
    return [int(page.locator("#crop" + name).input_value()) for name in ("X", "Y", "W", "H")]


def set_crop_rect(page, x, y, w, h):
    page.click("#cropReset")
    for name, value in zip(("X", "Y", "W", "H"), (x, y, w, h)):
        field = page.locator("#crop" + name)
        field.fill(str(value))
        field.press("Tab")


def drag_crop(page, selector, dx, dy):
    grip = page.locator(selector)
    grip.scroll_into_view_if_needed()
    bounds = grip.bounding_box()
    stage = page.locator("#cropStage").bounding_box()
    x = bounds["x"] + bounds["width"] / 2
    y = bounds["y"] + bounds["height"] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + dx * stage["width"] / 300,
                    y + dy * stage["height"] / 150, steps=6)
    page.mouse.up()


def check_crop_handles(page):
    expect(page.locator("[data-crop-handle]")).to_have_count(8)
    for direction in ("nw", "n", "ne", "e", "se", "s", "sw", "w"):
        set_crop_rect(page, 80, 30, 120, 80)
        dx = 8 if "e" in direction else -8 if "w" in direction else 5
        dy = 7 if "s" in direction else -7 if "n" in direction else 4
        drag_crop(page, f'[data-crop-handle="{direction}"]', dx, dy)
        expected = [80 + (dx if "w" in direction else 0),
                    30 + (dy if "n" in direction else 0),
                    120 + (dx if "e" in direction else -dx if "w" in direction else 0),
                    80 + (dy if "s" in direction else -dy if "n" in direction else 0)]
        result = crop_rect(page)
        assert all(abs(a - b) <= 1 for a, b in zip(result, expected)), (direction, expected, result)
    set_crop_rect(page, 80, 30, 120, 80)
    drag_crop(page, "#cropBox", 20, 10)
    assert all(abs(a - b) <= 1 for a, b in zip(crop_rect(page), (100, 40, 120, 80)))
    # Moving against image boundaries does not shrink the selection.
    drag_crop(page, "#cropBox", -150, -75)
    assert crop_rect(page) == [0, 0, 120, 80], crop_rect(page)
    # Pulling the left edge through the right edge clamps to the minimum width.
    set_crop_rect(page, 80, 30, 120, 80)
    drag_crop(page, '[data-crop-handle="w"]', 140, 0)
    assert crop_rect(page) == [184, 30, 16, 80], crop_rect(page)
    print("OK všech osm úchytů, posun výřezu, hranice a minimální rozměr", flush=True)


def crop_record(page, folder, filename="crop.webm"):
    page.locator("#formats label").nth(1).click()
    if page.locator("#limit").is_visible():
        page.locator("#options details summary").first.click()
    expect(page.locator("#cropChoice")).to_be_visible()
    expect(page.locator("#snapshotCropChoice")).to_be_hidden()
    page.check("#crop")
    expect(page.locator("#cropChoice label svg")).to_be_visible()
    expect(page.locator("#cropReturnHint")).to_be_visible()
    original_title = page.title()
    page.locator("#options details summary").first.click()
    page.fill("#limit", "0.03")
    page.click("#start")
    expect(page.locator("#cropDialog")).to_be_visible(timeout=15000)
    expect(page.locator("#crop")).to_be_disabled()
    # Simulate the tab being backgrounded by the system picker.
    expect(page.locator("#cropReturnHint")).to_be_hidden()
    page.evaluate("""() => {
      Object.defineProperty(document, 'hidden', {configurable: true, value: true});
      document.dispatchEvent(new Event('visibilitychange'));
    }""")
    expect(page).to_have_title("Vraťte se do Záznamníku")
    page.evaluate("""() => {
      Object.defineProperty(document, 'hidden', {configurable: true, value: false});
      document.dispatchEvent(new Event('visibilitychange'));
    }""")
    expect(page).to_have_title(original_title)
    page.evaluate("delete document.hidden")
    # Cancel before creating any recorder or OPFS working copy.
    page.click("#cropCancel")
    expect(page).to_have_title(original_title)
    expect(page.locator("#cropReturnHint")).to_be_visible()
    expect(page.locator("#crop")).to_be_enabled()
    expect(page.locator("#status")).to_contain_text("zrušen")
    expect(page.locator("#start")).to_be_enabled()
    assert page.evaluate("testStream.getTracks().every(t => t.readyState === 'ended')")
    page.click("#start")
    expect(page.locator("#cropDialog")).to_be_visible(timeout=15000)
    stage = page.locator("#cropStage").bounding_box()
    page.mouse.move(stage["x"] + stage["width"] * .6, stage["y"] + stage["height"] * .1)
    page.mouse.down()
    page.mouse.move(stage["x"] + stage["width"] * .9, stage["y"] + stage["height"] * .7, steps=6)
    page.mouse.up()
    assert 85 <= int(page.locator("#cropW").input_value()) <= 95
    check_crop_handles(page)
    page.click("#cropReset")
    page.fill("#cropX", "160")
    page.locator("#cropX").press("Tab")
    page.fill("#cropY", "20")
    page.locator("#cropY").press("Tab")
    page.fill("#cropW", "100")
    page.locator("#cropW").press("Tab")
    page.fill("#cropH", "80")
    page.locator("#cropH").press("Tab")
    # Chrome can renegotiate the captured tab's resolution while the dialog is open.
    # The dialog must remain open and preserve the relative crop, without starting.
    page.evaluate("resizeTestSource(600, 300)")
    expect(page.locator("#cropNotice")).to_contain_text("600 × 300", timeout=10000)
    expect(page.locator("#cropDialog")).to_be_visible()
    expect(page.locator("#cropConfirm")).to_be_enabled()
    assert crop_rect(page) == [320, 40, 200, 160], crop_rect(page)
    page.evaluate("resizeTestSource(450, 225)")
    expect(page.locator("#cropNotice")).to_contain_text("450 × 225", timeout=10000)
    expect(page.locator("#cropDialog")).to_be_visible()
    expect(page.locator("#status")).to_have_text("Vyberte oblast obrazu")
    assert crop_rect(page) == [240, 30, 150, 120], crop_rect(page)
    # The resize notification can precede delivery of the repainted frame.
    # Wait for the actual source preview, not just its dimensions, before
    # confirming. Still verify the very first frame of the resulting crop.
    page.wait_for_function("""() => {
      const video = document.querySelector("#cropStage video");
      if (!video || video.readyState < 2 || video.videoWidth !== 450 || video.videoHeight !== 225) return false;
      const sample = document.createElement("canvas");
      sample.width = 2; sample.height = 1;
      const ctx = sample.getContext("2d");
      ctx.drawImage(video, 0, 0, 2, 1);
      const p = ctx.getImageData(0, 0, 2, 1).data;
      return p[0] > 100 && p[0] > 5 * p[2] && p[6] > 100 && p[6] > 5 * p[4];
    }""", timeout=10000)
    print("OK výběr zůstává otevřený při opakované změně rozlišení", flush=True)
    target = folder / filename
    download(page, "#cropConfirm", target)
    check_media(target, True)
    dimensions = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=p=0", str(target)
    ], text=True).strip()
    assert dimensions == "150,120", dimensions
    # The source has a red left half and blue right half. The crop is entirely blue.
    pixels = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(target), "-frames:v", "1",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
    ])
    assert len(pixels) == 150 * 120 * 3, len(pixels)
    rgb = tuple(sum(pixels[i::3]) for i in range(3))
    assert rgb[2] > 5 * rgb[0], ("Incorrect source region", rgb)
    expect(page.locator("#crop-source, .crop-source")).to_have_count(0)
    assert page.evaluate("testStream.getTracks().every(t => t.readyState === 'ended')")
    print("OK ořez obrazu + zvuk, výběr myší, zrušení a správné pixely", flush=True)


def crop_snapshots(page, folder, offline=False):
    page.locator("#formats label").nth(1).click()
    if not page.locator("#limit").is_visible():
        page.locator("summary").first.click()
    page.check("#crop")
    page.fill("#limit", "0")
    page.uncheck("#autoSnapshots")
    page.click("#start")
    expect(page.locator("#cropDialog")).to_be_visible(timeout=15000)
    set_crop_rect(page, 160, 20, 100, 80)
    page.click("#cropConfirm")
    expect(page.locator("#snapshot")).to_be_enabled(timeout=10000)
    page.wait_for_timeout(700)
    page.click("#snapshot")
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 1")
    page.wait_for_timeout(1200)
    target = folder / ("offline-crop-shots.webm" if offline else "crop-shots.webm")
    download(page, "#stop", target)
    check_media(target, True)
    pdf = target.with_suffix(".pdf")
    download(page, "#snapshotPdf", pdf)
    pixels = check_pdf(pdf, 1, 100, 80)[0]
    assert pixels[2] > 5 * pixels[0], ("Screenshot escaped selected crop", pixels)
    video_pixels = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(target), "-frames:v", "1",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
    ])
    assert len(video_pixels) == 100 * 80 * 3
    assert sum(video_pixels[2::3]) > 5 * sum(video_pixels[0::3]), "Incorrect video region"
    expect(page.locator(".crop-source, .snapshot-source")).to_have_count(0)
    print("OK snímky v oříznuté oblasti a současný záznam videa", flush=True)


def audio_crop_snapshots(page, folder, offline=False):
    page.locator("#formats label").nth(0).click()
    expect(page.locator("#cropChoice")).to_be_hidden()
    expect(page.locator("#snapshotCropChoice")).to_be_visible()
    if not page.locator("#limit").is_visible():
        page.locator("summary").first.click()
    page.fill("#limit", "0")
    expect(page.locator("#cropReturnHint")).to_be_hidden()
    page.check("#snapshotCrop")
    expect(page.locator("#cropReturnHint")).to_be_visible()
    page.uncheck("#autoSnapshots")
    # Cancellation must only be reported when the region dialog was cancelled.
    page.evaluate("""() => {
      window.originalPicker = navigator.mediaDevices.getDisplayMedia;
      navigator.mediaDevices.getDisplayMedia = async () => {
        throw new DOMException("Test", "AbortError");
      };
    }""")
    page.click("#start")
    expect(page.locator("#status")).to_contain_text("Sdílení karty se nepodařilo zahájit")
    expect(page.locator("#cropDialog")).to_be_hidden()
    page.evaluate("navigator.mediaDevices.getDisplayMedia = window.originalPicker")
    page.click("#start")
    expect(page.locator("#cropDialog")).to_be_visible(timeout=15000)
    expect(page.locator("#cropTitle")).to_have_text("Vyberte oblast pro snímky")
    page.click("#cropCancel")
    expect(page.locator("#status")).to_have_text("Výběr oblasti byl zrušen.")
    expect(page.locator("#start")).to_be_enabled()
    page.click("#start")
    expect(page.locator("#cropDialog")).to_be_visible(timeout=15000)
    expect(page.locator("#status")).to_have_text("Vyberte oblast pro snímky")
    expect(page.locator("#clock")).to_have_text("00:00:00")
    set_crop_rect(page, 160, 20, 100, 80)
    page.click("#cropConfirm")
    expect(page.locator("#status")).to_have_text("Nahrávám zvuk")
    expect(page.locator("#snapshotCrop")).to_be_disabled()
    expect(page.locator("#snapshot")).to_be_enabled(timeout=10000)
    page.wait_for_timeout(700)
    page.click("#snapshot")
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 1")
    page.check("#autoSnapshots")
    page.evaluate("window.testColor = '#00a000'")
    expect(page.locator("#snapshotCount")).to_have_text("Snímky: 2", timeout=10000)
    page.uncheck("#autoSnapshots")
    target = folder / ("offline-audio-crop.webm" if offline else "audio-crop.webm")
    download(page, "#stop", target)
    check_media(target)  # Must be Opus only, with no VP8 video track.
    pdf = target.with_suffix(".pdf")
    download(page, "#snapshotPdf", pdf)
    blue, green = check_pdf(pdf, 2, 100, 80)
    assert blue[2] > 5 * blue[0], ("Manual screenshot escaped crop", blue)
    assert green[1] > 4 * max(green[0], green[2]), ("Automatic screenshot not updated", green)
    expect(page.locator(".crop-source, .snapshot-source")).to_have_count(0)
    expect(page.locator("#snapshotCrop")).to_be_enabled()
    page.uncheck("#snapshotCrop")
    expect(page.locator("#cropReturnHint")).to_be_hidden()
    page.evaluate("window.testColor = null")
    print("OK výběr oblasti pro ruční i automatické snímky při nahrávání samotného zvuku", flush=True)


def crop_resize(page, folder):
    page.fill("#limit", "0")
    page.click("#start")
    expect(page.locator("#cropDialog")).to_be_visible(timeout=15000)
    page.click("#cropConfirm")
    expect(page.locator("#status")).to_contain_text("Nahrávám vybranou oblast")
    page.wait_for_timeout(1200)
    with page.expect_download(timeout=20000) as event:
        page.evaluate("resizeTestSource(testSource.width + 20, testSource.height)")
    target = folder / "crop-resized.webm"
    event.value.save_as(target)
    expect(page.locator("#status")).to_contain_text("Rozlišení zdroje se změnilo")
    check_media(target, True)
    expect(page.locator(".crop-source")).to_have_count(0)
    print("OK bezpečné ukončení ořezu po změně rozlišení", flush=True)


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
    crop_record(page, folder)
    crop_resize(page, folder)
    snapshot_record(page, folder)
    crop_snapshots(page, folder)
    audio_crop_snapshots(page, folder)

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
    page.locator("img.install-diagram").evaluate("(image) => image.decode()")
    page.locator("footer img").evaluate("(image) => image.decode()")
    # rAF timestamps may be older than the play click, especially at start.
    # Reproduce that ordering before checking uninterrupted playback.
    page.evaluate("""() => {
      const raf = window.requestAnimationFrame.bind(window);
      let first = true;
      window.requestAnimationFrame = callback => raf(timestamp => {
        if (first) { first = false; callback(performance.now() - 50); }
        else callback(timestamp);
      });
    }""")
    play = page.locator("#demo-play")
    progress = page.locator("#demo-progress")
    expect(play).to_have_text("▶ Přehrát")
    play.click()
    expect(play).to_have_text("Pozastavit")
    expect(play).to_have_class("demo-play demo-pause-icon")
    assert play.evaluate("""el => {
      const icon = getComputedStyle(el, "::before");
      return icon.borderLeftWidth === "3px" && icon.borderRightWidth === "3px" && icon.borderTopWidth === "0px" && icon.borderBottomWidth === "0px";
    }""")
    page.wait_for_function("Number(document.querySelector('#demo-progress').value) >= 1", timeout=6000)
    play.click()
    expect(play).to_have_text("▶ Přehrát")
    expect(play).to_have_class("demo-play")
    paused_at = progress.input_value()
    page.wait_for_timeout(250)
    assert progress.input_value() == paused_at
    page.click("#demo-next")
    expect(page.locator("#demo-title")).to_have_text("Nastavte Záznamník")
    page.click("#demo-prev")
    expect(page.locator("#demo-title")).to_have_text("Připravte si přednášku")
    progress.evaluate("(el) => { el.value = 25; el.dispatchEvent(new Event('input')); }")
    expect(page.locator("#demo-player")).to_have_class("demo-pause-icon")
    expect(page.locator("#demo-player")).to_have_text("")
    progress.evaluate("(el) => { el.value = el.max; el.dispatchEvent(new Event('input')); }")
    expect(play).to_have_text("↻ Znovu")
    play.click()
    page.wait_for_function("Number(document.querySelector('#demo-progress').value) >= 0.3 && Number(document.querySelector('#demo-progress').value) < 3", timeout=6000)
    play.click()
    expect(play).to_have_text("▶ Přehrát")
    print("OK animovaný návod: přehrávání, pauza, kroky a opakování", flush=True)
    page.goto(url)
    page.locator("footer img").evaluate("(image) => image.decode()")
    record(page, folder, "audio")
    crop_record(page, folder, "offline-crop.webm")
    snapshot_record(page, folder, offline=True)
    crop_snapshots(page, folder, offline=True)
    audio_crop_snapshots(page, folder, offline=True)
    assert not errors, errors
    expect(page.locator("#header-help")).to_have_attribute("href", "./jak-to-funguje/")
    expect(page.locator('footer a[href="./jak-to-funguje/"]')).to_have_count(0)
    print("OK nahrávání v PWA bez připojení")


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory="public")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, TemporaryDirectory() as tmp:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
            run(browser, f"http://127.0.0.1:{server.server_port}/", Path(tmp))
            browser.close()
