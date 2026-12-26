"use strict";
const $ = (id) => document.getElementById(id),
  put = (id, t) => ($(id).textContent = t);
const fmt = (n) =>
  n >= 1e9
    ? (n / 1e9).toLocaleString("cs-CZ", { maximumFractionDigits: 1 }) + " GB"
    : (n / 1e6).toLocaleString("cs-CZ", {
        maximumFractionDigits: n >= 1e7 ? 0 : 2,
      }) + " MB";
function time(ms) {
  let n = Math.floor(Math.max(0, ms) / 1000);
  return [Math.floor(n / 3600), Math.floor(n / 60) % 60, n % 60]
    .map((s) => String(s).padStart(2, "0"))
    .join(":");
}
let dir,
  busy = false,
  current,
  free,
  lock,
  working = false;
const offline = location.protocol === "file:";
async function init() {
  try {
    dir = await (
      await navigator.storage.getDirectory()
    ).getDirectoryHandle("zaznamnik", { create: true });
    await list();
  } catch {
    dir = null;
    $("disk").checked = false;
    $("disk").disabled = true;
  }
  $("mute").disabled =
    !navigator.mediaDevices?.getSupportedConstraints?.()
      .suppressLocalAudioPlayback;
  if ($("mute").disabled) {
    $("mute").checked = false;
    put("muteHelp", "Tento prohlížeč nepodporuje ztlumení poslechu. Zvuk z vybrané karty při nahrávání uslyšíte.");
  }
  $("save").hidden = !window.showSaveFilePicker;
  await quota();
}
async function quota() {
  try {
    const q = await navigator.storage.estimate();
    free = q.quota - q.usage;
  } catch {}
  estimate();
}
function audioRate(video) {
  return !video && $("compact").checked ? 32000 : 96000;
}
function updateCropReturnHint() {
  const video = document.querySelector("input[name=mode]:checked").value === "video";
  $("cropReturnHint").hidden = busy || !(video ? $("crop").checked : $("snapshotCrop").checked);
}
function estimate() {
  const video = document.querySelector("input[name=mode]:checked").value === "video";
  $("compactChoice").hidden = video;
  $("cropChoice").hidden = !video;
  $("snapshotCropChoice").hidden = video;
  updateCropReturnHint();
  const min = +$("limit").value || 60;
  const n = (audioRate(video) + (video ? 1800000 : 0)) * min * 60 / 8;
  const box = $("estimate");
  box.textContent =
    min === 60
      ? "Hodina záznamu zabere přibližně "
      : "Záznam na " + min.toLocaleString("cs-CZ") + " min zabere přibližně ";
  const amount = document.createElement("strong");
  amount.textContent = fmt(n);
  box.append(amount, ". ");
  if (!$("disk").checked) box.append("Pouze v paměti, bez zálohy.");
  else if (Number.isFinite(free)) {
    const space = document.createElement("strong");
    space.textContent = fmt(free);
    box.append(
      "V prohlížeči zbývá asi ",
      space,
      ".",
      free < n ? " Místo nemusí stačit." : "",
    );
  }
}
$("options").oninput = estimate;
$("crop").oninput = $("snapshotCrop").oninput = updateCropReturnHint;
async function list() {
  if (!dir) return;
  const files = [];
  for await (const [key, h] of dir.entries()) {
    if (h.kind !== "file" || !key.endsWith(".webm")) continue;
    try {
      files.push(await h.getFile());
    } catch {}
  }
  $("archives").replaceChildren();
  $("recovery").hidden = !files.length;
  for (const file of files.sort((a, b) => b.lastModified - a.lastModified)) {
    const el = document.createElement("div");
    el.textContent = file.name + " · " + fmt(file.size);
    function action(title, f) {
      const b = document.createElement("button");
      b.textContent = title;
      b.onclick = async () => {
        if (busy || working) return;
        try {
          await f();
        } catch {
          put("status", "Kopie je používána nebo již není dostupná.");
        }
      };
      el.append(b);
    }
    if (file.size)
      action("Otevřít záznam", async () => {
        if (current?.key !== file.name && !canDiscardSnapshots()) return;
        show(file, file.name, file.name, current?.key === file.name ? current.snapshots : [], current?.key === file.name && current.pdfExported);
        $("result").scrollIntoView();
      });
    action("Smazat pracovní kopii", async () => {
      if (confirm("Trvale smazat pracovní kopii " + file.name + "?")) {
        if (current?.key === file.name && !canDiscardSnapshots()) return;
        await dir.removeEntry(file.name);
        if (current?.key === file.name) {
          $("preview").pause();
          URL.revokeObjectURL(current.url);
          current = null;
          resetSnapshotReview();
          $("result").hidden = true;
        }
        await list();
        await quota();
      }
    });
    $("archives").append(el);
  }
}
function writer() {
  let h,
    n = 0,
    queue = Promise.resolve();
  self.onmessage = ({ data }) => {
    queue = queue
      .then(async () => {
        if (data.handle) {
          h = await data.handle.createSyncAccessHandle();
          postMessage("ready");
        } else if (data === "close") {
          h.flush();
          h.close();
          postMessage("done");
        } else {
          const bytes = new Uint8Array(await data.arrayBuffer());
          let off = 0;
          while (off < bytes.length) {
            const k = h.write(bytes.subarray(off), { at: n });
            if (!k) throw Error("Zápis selhal");
            off += k;
            n += k;
          }
          h.flush();
          postMessage(n);
        }
      })
      .catch(() => {
        try {
          h.close();
        } catch {}
        postMessage("error");
        self.close();
      });
  };
}
function worker(fn) {
  const url = URL.createObjectURL(
    new Blob(["(" + fn.toString() + ")()"], { type: "text/javascript" }),
  );
  const w = new Worker(url);
  URL.revokeObjectURL(url);
  return w;
}
let wakeActive = false,
  wakeVersion = 0;
function releaseScreen() {
  wakeVersion++;
  const previous = lock;
  lock = null;
  previous?.release().catch(() => {});
  put("wake", "");
}
async function wake() {
  if (!wakeActive || !$("awake").checked) return;
  if (document.hidden) {
    releaseScreen();
    return;
  }
  if (lock && !lock.released) return;
  const version = ++wakeVersion;
  try {
    const req = await navigator.wakeLock.request("screen");
    if (version !== wakeVersion || !wakeActive || document.hidden) {
      await req.release();
      return;
    }
    if (req.released) {
      put("wake", "Obrazovka může zhasnout");
      return;
    }
    lock = req;
    put("wake", "Udržování obrazovky zapnuto");
    req.onrelease = () => {
      if (lock === req) {
        lock = null;
        put("wake", "Obrazovka může zhasnout");
      }
    };
  } catch {
    if (version === wakeVersion) put("wake", "Obrazovka může zhasnout");
  }
}
document.onvisibilitychange = wake;
window.onbeforeunload = (e) => {
  if (busy || working || (current?.snapshots?.length && !current.pdfExported)) {
    e.preventDefault();
    e.returnValue = "";
  }
};
function toggle(on) {
  busy = on;
  updateCropReturnHint();
  $("options").disabled = $("start").disabled = $("crop").disabled = $("snapshotCrop").disabled = on;
  $("stop").hidden = !on;
  $("recovery").inert = on;
  $("result").inert = on;
}
// The source tab is never recorded directly when cropping is enabled.
async function croppedStream(source, onProblem, recordVideo) {
  const [original] = source.getVideoTracks();
  const audio = source.getAudioTracks();
  const dialog = $("cropDialog"), stage = $("cropStage"), box = $("cropBox");
  put("cropTitle", recordVideo ? "Vyberte oblast obrazu" : "Vyberte oblast pro snímky");
  const fields = ["cropX", "cropY", "cropW", "cropH"].map($);
  const input = document.createElement("video");
  input.muted = true;
  input.playsInline = true;
  input.tabIndex = -1;
  input.setAttribute("aria-hidden", "true");
  input.srcObject = new MediaStream([original]);
  stage.prepend(input);
  let canvasTrack, timer, frame, timeout, rect, width, height, drag;
  let disposed = false, fault = false, lastDraw = -Infinity;
  function dispose() {
    if (disposed) return;
    disposed = true;
    clearTimeout(timeout);
    clearInterval(timer);
    if (frame !== undefined) input.cancelVideoFrameCallback?.(frame);
    canvasTrack?.stop();
    input.onresize = null;
    input.pause();
    input.srcObject = null;
    input.remove();
  }
  function sameSize() {
    return input.videoWidth === width && input.videoHeight === height;
  }
  function setRect(x, y, w, h) {
    x = Math.max(0, Math.min(width - 16, Math.round(x)));
    y = Math.max(0, Math.min(height - 16, Math.round(y)));
    w = Math.max(16, Math.min(width - x, Math.round(w)));
    h = Math.max(16, Math.min(height - y, Math.round(h)));
    rect = { x, y, w, h };
    [x, y, w, h].forEach((value, i) => { fields[i].value = value; });
    fields[0].max = width - 16;
    fields[1].max = height - 16;
    fields[2].max = width - x;
    fields[3].max = height - y;
    box.classList.toggle("at-left", x === 0);
    box.classList.toggle("at-top", y === 0);
    box.classList.toggle("at-right", x + w === width);
    box.classList.toggle("at-bottom", y + h === height);
    box.classList.toggle("full", w === width && h === height);
    Object.assign(box.style, {
      left: x / width * 100 + "%",
      top: y / height * 100 + "%",
      width: w / width * 100 + "%",
      height: h / height * 100 + "%",
    });
  }
  function readFields() {
    const values = fields.map((el) => el.valueAsNumber);
    if (!values.every(Number.isFinite)) {
      setRect(rect.x, rect.y, rect.w, rect.h);
      return;
    }
    setRect(...values);
  }
  const clamp = (n, min, max) => Math.max(min, Math.min(max, n));
  function point(e, bounded = true) {
    const b = input.getBoundingClientRect();
    const x = (e.clientX - b.left) / b.width * width,
      y = (e.clientY - b.top) / b.height * height;
    return {
      x: bounded ? clamp(x, 0, width) : x,
      y: bounded ? clamp(y, 0, height) : y,
    };
  }
  try {
    await Promise.race([
      input.play(),
      new Promise((_, reject) => {
        timeout = setTimeout(() => reject(Error("Náhled obrazu není dostupný.")), 12000);
      }),
    ]);
    clearTimeout(timeout);
    width = input.videoWidth;
    height = input.videoHeight;
    if (width < 16 || height < 16 || original.readyState === "ended")
      throw Error("Zdrojový obraz není dostupný.");
    setRect(0, 0, width, height);
    await new Promise((resolve, reject) => {
      const tracks = source.getTracks(), notice = $("cropNotice");
      let available = true, settled = false;
      function stopDrag() {
        const id = drag?.id;
        drag = null;
        if (id !== undefined && stage.hasPointerCapture(id)) stage.releasePointerCapture(id);
      }
      function setAvailable(on) {
        available = on;
        box.hidden = !on;
        fields.forEach((el) => { el.disabled = !on; });
        $("cropReset").disabled = $("cropConfirm").disabled = !on;
      }
      function showNotice(message = "") {
        if (!notice) return;
        notice.textContent = message;
        notice.hidden = !message;
      }
      function done(error) {
        if (settled) return;
        settled = true;
        tracks.forEach((track) => track.removeEventListener("ended", ended));
        input.removeEventListener("resize", resized);
        dialog.oncancel = null;
        stage.onpointerdown = stage.onpointermove = stage.onpointerup =
          stage.onpointercancel = stage.onlostpointercapture = null;
        stopDrag();
        fields.forEach((el) => { el.onchange = null; });
        $("cropReset").onclick = $("cropConfirm").onclick = $("cropCancel").onclick = null;
        dialog.close();
        error ? reject(error) : resolve();
      }
      function ended() { done(Error("Sdílení skončilo před zahájením záznamu.")); }
      function resized() {
        const w = input.videoWidth, h = input.videoHeight;
        if (w < 16 || h < 16) {
          stopDrag();
          setAvailable(false);
          showNotice("Čekám na obraz ze sdílené karty…");
          return false;
        }
        if (sameSize() && available) return true;
        stopDrag();
        // Keep the relative selection when Chrome changes the capture size.
        // Never start recording automatically after such a change.
        const x = Math.round(rect.x * w / width),
          y = Math.round(rect.y * h / height),
          right = Math.round((rect.x + rect.w) * w / width),
          bottom = Math.round((rect.y + rect.h) * h / height);
        width = w;
        height = h;
        setRect(x, y, right - x, bottom - y);
        setAvailable(true);
        showNotice("Rozlišení zdroje: " + w + " × " + h + " px. Výřez se přizpůsobil, před potvrzením jej zkontrolujte.");
        return false;
      }
      function cancel() { done(Error("Výběr oblasti byl zrušen.")); }
      dialog.oncancel = (e) => { e.preventDefault(); cancel(); };
      $("cropCancel").onclick = cancel;
      $("cropReset").onclick = () => setRect(0, 0, width, height);
      $("cropConfirm").onclick = () => {
        if (!resized()) return;
        readFields();
        done();
      };
      fields.forEach((el) => { el.onchange = readFields; });
      stage.onpointerdown = (e) => {
        if (e.button !== 0 || !e.isPrimary || drag || !available) return;
        const handle = e.target.closest("[data-crop-handle]")?.dataset.cropHandle;
        const mode = handle ? "resize" : e.target === box && !box.classList.contains("full")
          ? "move" : "draw";
        drag = { id: e.pointerId, mode, handle, anchor: point(e, mode === "draw"), start: rect };
        stage.setPointerCapture(e.pointerId);
        e.preventDefault();
      };
      function updateDrag(e) {
        if (!drag || drag.id !== e.pointerId) return;
        const { mode, handle, anchor, start } = drag;
        const p = point(e, mode === "draw");
        const dx = Math.round(p.x - anchor.x), dy = Math.round(p.y - anchor.y);
        if (mode === "move") {
          setRect(clamp(start.x + dx, 0, width - start.w),
            clamp(start.y + dy, 0, height - start.h), start.w, start.h);
        } else if (mode === "resize") {
          let left = start.x, top = start.y,
            right = start.x + start.w, bottom = start.y + start.h;
          if (handle.includes("w")) left = clamp(left + dx, 0, right - 16);
          if (handle.includes("e")) right = clamp(right + dx, left + 16, width);
          if (handle.includes("n")) top = clamp(top + dy, 0, bottom - 16);
          if (handle.includes("s")) bottom = clamp(bottom + dy, top + 16, height);
          setRect(left, top, right - left, bottom - top);
        } else {
          if (Math.abs(dx) < 16 || Math.abs(dy) < 16) return;
          setRect(Math.min(p.x, anchor.x), Math.min(p.y, anchor.y),
            Math.abs(p.x - anchor.x), Math.abs(p.y - anchor.y));
        }
      }
      stage.onpointermove = updateDrag;
      stage.onpointerup = (e) => {
        if (drag?.id !== e.pointerId) return;
        updateDrag(e);
        drag = null;
      };
      stage.onpointercancel = stage.onlostpointercapture = (e) => {
        if (drag?.id === e.pointerId) drag = null;
      };
      tracks.forEach((track) => track.addEventListener("ended", ended));
      input.addEventListener("resize", resized);
      showNotice();
      setAvailable(true);
      dialog.showModal();
      if (tracks.some((track) => track.readyState === "ended")) ended();
      else resized();
    });
    input.className = "crop-source";
    document.body.append(input);
    const canvas = document.createElement("canvas");
    canvas.width = rect.w;
    canvas.height = rect.h;
    const context = canvas.getContext("2d", { alpha: false });
    if (!context || (recordVideo && !canvas.captureStream)) throw Error("Prohlížeč nepodporuje ořez.");
    function draw() {
      if (disposed || fault) return;
      if (!sameSize()) {
        fault = true;
        onProblem("Rozlišení zdroje se změnilo. Záznam byl ukončen.");
        return;
      }
      if (input.readyState < 2 || performance.now() - lastDraw < 30) return;
      try {
        lastDraw = performance.now();
        context.drawImage(input, rect.x, rect.y, rect.w, rect.h, 0, 0, rect.w, rect.h);
      } catch {
        fault = true;
        onProblem("Ořez obrazu se nezdařil. Záznam byl ukončen.");
      }
    }
    draw();
    if (fault) throw Error("Zdrojový obraz se změnil.");
    // Audio-only mode uses the canvas exclusively for screenshots, never video encoding.
    let cropped;
    if (recordVideo) {
      cropped = canvas.captureStream(30);
      [canvasTrack] = cropped.getVideoTracks();
      if (!canvasTrack) throw Error("Oříznutý obraz není dostupný.");
      audio.forEach((track) => cropped.addTrack(track));
    }
    // Video frame callbacks follow the source; a timer also redraws static frames
    // and detects changes when rendering callbacks are delayed.
    function next() {
      draw();
      if (!disposed && !fault) frame = input.requestVideoFrameCallback(next);
    }
    if (input.requestVideoFrameCallback) frame = input.requestVideoFrameCallback(next);
    input.onresize = draw;
    timer = setInterval(draw, 33);
    return { stream: cropped, canvas, dispose };
  } catch (e) {
    dispose();
    throw e;
  }
}

// Screenshots are independent of MediaRecorder: they never alter its stream.
// The source is the captured tab, or the already-cropped canvas.
function snapshotSession(track, canvas, started) {
  const images = [];
  let bytes = 0, pending, ended = false, limited = false, timer, frame,
    lastSample = -Infinity, baseline, candidate, candidateAt, lastShot = -Infinity;
  const input = canvas || document.createElement("video");
  const thumb = document.createElement("canvas");
  thumb.width = 112;
  thumb.height = 64;
  const small = thumb.getContext("2d", { alpha: false, willReadFrequently: true });
  const button = $("snapshot"), auto = $("autoSnapshots");
  $("snapshotLive").hidden = false;
  button.disabled = true;
  put("snapshotCount", "Snímky: 0");
  put("snapshotNotice", "Snímky jsou do exportu pouze v paměti.");
  function ready() {
    return !ended && (canvas || input.readyState >= 2 && input.videoWidth && input.videoHeight);
  }
  function signature() {
    small.drawImage(input, 0, 0, thumb.width, thumb.height);
    return small.getImageData(0, 0, thumb.width, thumb.height).data;
  }
  // Fraction of pixels with a perceptible color change.
  function difference(a, b) {
    if (!a || !b) return 1;
    let changed = 0;
    for (let i = 0; i < a.length; i += 4)
      if (Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i+1] - b[i+1]),
          Math.abs(a[i+2] - b[i+2])) > 30) changed++;
    return changed / (a.length / 4);
  }
  function limit() {
    limited = true;
    button.disabled = true;
    put("snapshotNotice", "Dosažen limit snímků (500 nebo 100 MB). Nahrávání pokračuje.");
  }
  function capture(sig) {
    if (!ready() || pending || limited) return;
    if (images.length >= 500 || bytes >= 100e6) { limit(); return; }
    try {
      const photo = document.createElement("canvas");
      photo.width = canvas ? canvas.width : input.videoWidth;
      photo.height = canvas ? canvas.height : input.videoHeight;
      photo.getContext("2d", { alpha: false }).drawImage(input, 0, 0);
      const at = performance.now() - started;
      const next = sig || signature();
      button.disabled = true;
      pending = new Promise((resolve) => photo.toBlob(resolve, "image/jpeg", .91))
        .then((blob) => {
          if (!blob) throw Error("Snímek není dostupný.");
          if (bytes + blob.size > 100e6) { limit(); return; }
          images.push({ blob, width: photo.width, height: photo.height, at });
          bytes += blob.size;
          baseline = next;
          candidate = null;
          lastShot = performance.now();
          put("snapshotCount", "Snímky: " + images.length);
          put("snapshotNotice", "Poslední snímek: " + time(at) + " · Do exportu jen v paměti.");
          if (images.length >= 500 || bytes >= 100e6) limit();
        })
        .catch(() => put("snapshotNotice", "Snímek se nepodařilo pořídit. Nahrávání pokračuje."))
        .finally(() => {
          photo.width = photo.height = 0;
          pending = null;
          button.disabled = ended || limited;
        });
      return pending;
    } catch {
      put("snapshotNotice", "Snímek se nepodařilo pořídit. Nahrávání pokračuje.");
    }
  }
  function sample() {
    if (!ready() || limited) return;
    button.disabled = Boolean(pending);
    const now = performance.now();
    if (!auto.checked || pending || now - lastSample < 450) return;
    lastSample = now;
    try {
      const sig = signature();
      // Ignore cursor movement and other very small changes. For an automatic
      // shot require the new scene to persist for at least 0.6 seconds.
      if (baseline && difference(sig, baseline) < .015) {
        candidate = null;
        return;
      }
      if (!candidate || difference(sig, candidate) > .01) {
        candidate = sig;
        candidateAt = now;
      } else if (now - candidateAt >= 600 && now - lastShot >= 2000) {
        capture(sig);
      }
    } catch {
      put("snapshotNotice", "Automatické snímání není dostupné. Nahrávání pokračuje.");
    }
  }
  button.onclick = () => capture();
  auto.onchange = () => { candidate = null; };
  if (!canvas) {
    input.className = "snapshot-source";
    input.muted = true;
    input.playsInline = true;
    input.setAttribute("aria-hidden", "true");
    input.tabIndex = -1;
    input.srcObject = new MediaStream([track]);
    document.body.append(input);
    input.play().catch(() => {
      if (!ended) put("snapshotNotice", "Zdroj snímků není dostupný. Nahrávání pokračuje.");
    });
    function next() {
      if (ended) return;
      sample();
      frame = input.requestVideoFrameCallback(next);
    }
    if (input.requestVideoFrameCallback) frame = input.requestVideoFrameCallback(next);
  }
  timer = setInterval(sample, 500);
  sample();
  return {
    images,
    stop() {
      ended = true;
      clearInterval(timer);
      if (frame !== undefined) input.cancelVideoFrameCallback?.(frame);
      button.disabled = true;
      button.onclick = auto.onchange = null;
      if (!canvas) {
        input.pause();
        input.srcObject = null;
        input.remove();
      }
      $("snapshotLive").hidden = true;
      return pending;
    },
  };
}

// A small, dependency-free PDF writer. JPEG data is embedded without a second
// compression pass; offsets and stream lengths are measured in bytes.
function screenshotPdf(images) {
  const encoder = new TextEncoder(), parts = [], offsets = [0];
  let length = 0;
  function add(value) {
    const part = typeof value === "string" ? encoder.encode(value) : value;
    parts.push(part);
    length += part instanceof Blob ? part.size : part.byteLength;
  }
  function object(id, ...body) {
    offsets[id] = length;
    add(id + " 0 obj\n");
    body.forEach(add);
    add("\nendobj\n");
  }
  add("%PDF-1.4\n%\u00e2\u00e3\u00cf\u00d3\n");
  object(1, "<< /Type /Catalog /Pages 2 0 R >>");
  object(2, "<< /Type /Pages /Count " + images.length + " /Kids [" +
    images.map((_, i) => (4 + 3*i) + " 0 R").join(" ") + "] >>");
  object(3, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>");
  images.forEach(({ blob, width, height, at }, i) => {
    const id = 4 + 3*i;
    const [pw, ph] = width >= height ? [842, 595] : [595, 842];
    const scale = Math.min((pw - 48) / width, (ph - 72) / height);
    const w = width * scale, h = height * scale;
    const x = (pw - w) / 2, y = 48 + (ph - 72 - h) / 2;
    const stamp = time(at);
    const n = (v) => v.toFixed(3);
    const commands = "q\n" + n(w) + " 0 0 " + n(h) + " " + n(x) + " " +
      n(y) + " cm\n/Im Do\nQ\nBT /F1 14 Tf " + n(pw / 2 - stamp.length * 3.5) +
      " 22 Td (" + stamp + ") Tj ET\n";
    object(id, "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 " + pw + " " + ph +
      "] /Resources << /Font << /F1 3 0 R >> /XObject << /Im " + (id+1) +
      " 0 R >> >> /Contents " + (id+2) + " 0 R >>");
    object(id+1, "<< /Type /XObject /Subtype /Image /Width " + width + " /Height " +
      height + " /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length " +
      blob.size + " >>\nstream\n", blob, "\nendstream");
    object(id+2, "<< /Length " + encoder.encode(commands).length + " >>\nstream\n", commands, "endstream");
  });
  const xref = length;
  add("xref\n0 " + offsets.length + "\n0000000000 65535 f \n");
  for (const offset of offsets.slice(1)) add(String(offset).padStart(10, "0") + " 00000 n \n");
  add("trailer\n<< /Size " + offsets.length + " /Root 1 0 R >>\nstartxref\n" + xref + "\n%%EOF\n");
  return new Blob(parts, { type: "application/pdf" });
}
function canDiscardSnapshots() {
  return !current?.snapshots?.length || current.pdfExported ||
    confirm("Snímky ještě nebyly exportovány do PDF. Chcete pokračovat bez jejich uložení?");
}

$("start").onclick = async () => {
  if (busy || working || !$("limit").reportValidity() || !canDiscardSnapshots()) return;
  const video =
      document.querySelector("input[name=mode]:checked").value === "video",
    ms = Number($("limit").value) * 60000,
    sil = +$("silence").value * 1000;
  const name =
    ($("name")
      .value.trim()
      .replace(/[\\/:*?"<>|]/g, "-") || "Záznam") +
    "-" +
    Date.now() +
    (video ? "-video" : "-audio") +
    ".webm";
  const memory = [],
    disk = $("disk").checked;
  let stream,
    crop,
    snapshots,
    snapshotDone,
    cropProblem = "",
    ctx,
    rec,
    w,
    handle,
    timer,
    start,
    last,
    heard = false,
    total = 0,
    saved = 0,
    failed = "",
    ending = false,
    reason = "",
    closed,
    finish;
  function release() {
    $("status").classList.remove("live");
    $("level").value = 0;
    clearInterval(timer);
    snapshotDone = snapshots?.stop();
    crop?.dispose();
    stream?.getTracks().forEach((t) => t.stop());
    ctx?.close();
    wakeActive = false;
    releaseScreen();
  }
  function stop(why) {
    if (ending) return;
    ending = true;
    reason = why;
    $("stop").disabled = true;
    if (rec?.state === "recording") rec.stop();
    else if (!start) finishRecord();
  }
  async function finishRecord() {
    ending = true;
    release();
    put("status", "Dokončuji záznam…");
    try {
      if (w) {
        w.postMessage("close");
        await closed;
        w.terminate();
      }
      const file = handle
        ? await handle.getFile()
        : new Blob(memory, { type: rec.mimeType });
      if (!file.size) {
        if (handle) await dir.removeEntry(name);
        put("status", failed || "Bez záznamu");
        return;
      }
      if (file.size !== total) failed = "Neúplný zápis";
      await snapshotDone;
      show(file, name, handle ? name : null, snapshots?.images || []);
      put("status", failed || reason || "Hotovo");
      put("size", fmt(file.size));
      put("sync", handle ? "Pracovní kopie na disku" : "Pouze v paměti");
      put(
        "alert",
        failed
          ? "Zkontrolujte zachovanou část."
          : !heard
            ? "Nebyl zjištěn zvuk. Zkontrolujte záznam."
            : "",
      );
      $("download").click();
    } catch {
      put("status", "Export se nezdařil. Zkontrolujte pracovní kopie.");
    } finally {
      toggle(false);
      await list();
      await quota();
    }
  }
  try {
    if (!navigator.mediaDevices?.getDisplayMedia || !window.MediaRecorder)
      throw Error(
        "Použijte Chrome nebo Edge na počítači přes HTTPS nebo místní soubor.",
      );
    toggle(true);
    $("preview").pause();
    $("stop").hidden = true;
    for (const k of ["alert", "sync", "left"]) put(k, "");
    put("status", "Vyberte kartu se zvukem");
    put("size", "0 MB");
    $("clock").value = time(0);
    ctx = new AudioContext();
    ctx.resume();
    stream = await navigator.mediaDevices.getDisplayMedia({
      video: { displaySurface: "browser" },
      audio: { suppressLocalAudioPlayback: $("mute").checked },
      selfBrowserSurface: "exclude",
      surfaceSwitching: "exclude",
      systemAudio: "exclude",
    });
    const [v] = stream.getVideoTracks(),
      [a] = stream.getAudioTracks();
    if (v?.getSettings().displaySurface !== "browser")
      throw Error("Vyberte kartu, nikoli okno nebo obrazovku.");
    if (!a) throw Error("Chybí zvuk. Zapněte sdílení zvuku karty.");
    const audio = new MediaStream([a]),
      meter = ctx.createAnalyser(),
      buf = new Float32Array(2048);
    ctx.createMediaStreamSource(audio).connect(meter);
    if (video ? $("crop").checked : $("snapshotCrop").checked) {
      put("status", video ? "Vyberte oblast obrazu" : "Vyberte oblast pro snímky");
      const originalTitle = document.title;
      const remind = () => {
        document.title = document.hidden ? "Vraťte se do Záznamníku" : originalTitle;
      };
      document.addEventListener("visibilitychange", remind);
      remind();
      try {
        crop = await croppedStream(stream, (problem) => {
          cropProblem = problem;
          if (timer) stop(problem);
        }, video);
      } finally {
        document.removeEventListener("visibilitychange", remind);
        document.title = originalTitle;
      }
    }
    if (cropProblem) throw Error(cropProblem);
    rec = new MediaRecorder(video ? (crop?.stream || stream) : audio, {
      mimeType: video ? "video/webm;codecs=vp8,opus" : "audio/webm;codecs=opus",
      audioBitsPerSecond: audioRate(video),
      videoBitsPerSecond: 1800000,
    });
    if (disk) {
      handle = await dir.getFileHandle(name, { create: true });
      w = worker(writer);
      closed = new Promise((resolve) => (finish = resolve));
      await new Promise((resolve, reject) => {
        const fail = () => {
          failed = "Zápis na disk selhal";
          finish();
          reject(
            Error(
              "Disk není dostupný. Zkontrolujte místo nebo vypněte pracovní kopii.",
            ),
          );
          if (timer) stop(failed);
        };
        w.onerror = fail;
        w.onmessage = ({ data }) => {
          if (data === "ready") resolve();
          else if (data === "done") finish();
          else if (data === "error") fail();
          else {
            saved = data;
            put("sync", "Uloženo " + fmt(saved));
          }
        };
        w.postMessage({ handle });
      });
    }
    if (cropProblem) throw Error(cropProblem);
    if (a.readyState === "ended" || v.readyState === "ended")
      throw Error("Sdílení již skončilo.");
    wakeActive = true;
    wake();
    $("result").hidden = true;
    $("stop").hidden = false;
    $("stop").disabled = false;
    $("stop").onclick = () => stop("Zastaveno");
    v.onended = a.onended = () => stop("Sdílení skončilo");
    rec.ondataavailable = ({ data }) => {
      if (!data.size) return;
      total += data.size;
      put("size", fmt(total));
      if (w) {
        w.postMessage(data);
        if (total - saved > 64e6) stop("Pomalý zápis na disk");
      } else memory.push(data);
    };
    rec.onstop = finishRecord;
    rec.onerror = () => {
      failed = "Přerušené nahrávání";
      stop(failed);
    };
    put("status", "Čekám na zvuk…");
    function tick() {
      if (ending) return;
      const now = performance.now();
      meter.getFloatTimeDomainData(buf);
      let peak = 0;
      for (const x of buf) peak = Math.max(peak, Math.abs(x));
      $("level").value = Math.sqrt(peak);
      if (peak > 0.003) {
        heard = true;
        last = now;
      }
      if (!start) {
        if ($("auto").checked && !heard) return;
        rec.start(5000);
        start = last = now;
        try { snapshots = snapshotSession(v, crop?.canvas, start); }
        catch { put("snapshotNotice", "Snímání není dostupné. Nahrávání pokračuje."); }
        $("status").classList.add("live");
        put("status", "Nahrávám " + (video ? (crop ? "vybranou oblast a zvuk" : "obraz a zvuk") : "zvuk"));
      }
      const dt = now - start,
        quiet = now - last;
      $("clock").value = time(dt);
      put("left", ms ? "Zbývá " + time(ms - dt) : "Bez časového limitu");
      put(
        "alert",
        quiet > 5000
          ? sil && heard
            ? "Ticho · zastavení za " +
              Math.ceil(Math.max(0, sil - quiet) / 1000) +
              " s"
            : "Je ticho. Ověřte přehrávání."
          : "",
      );
      if (ms && dt >= ms) stop("Časový limit");
      else if (sil && heard && quiet >= sil) stop("Ukončeno po tichu");
    }
    timer = setInterval(tick, 80);
    tick();
  } catch (e) {
    release();
    w?.terminate();
    if (handle) {
      try {
        if (!(await handle.getFile()).size) await dir.removeEntry(name);
      } catch {}
    }
    toggle(false);
    put(
      "status",
      e.name === "NotAllowedError"
        ? "Sdílení bylo zrušeno nebo zamítnuto."
        : e.name === "AbortError"
          ? stream ? "Příprava záznamu byla přerušena. Zkuste to znovu."
            : "Sdílení karty se nepodařilo zahájit. Zkuste to znovu."
          : e.message,
    );
  }
};
// Only the current review page has image URLs. Never re-encode or change captures.
const snapshotsPerPage = 12;
let snapshotPage = 0, snapshotUrls = [], lastRemovedSnapshot = null;
function clearSnapshotGrid() {
  $("snapshotGrid").replaceChildren();
  snapshotUrls.forEach((url) => URL.revokeObjectURL(url));
  snapshotUrls = [];
}
function resetSnapshotReview() {
  $("snapshotReview").open = false;
  clearSnapshotGrid();
  snapshotPage = 0;
  lastRemovedSnapshot = null;
}
function updateSnapshotResult() {
  const count = current?.snapshots.length || 0;
  $("snapshotResult").hidden = !count && !lastRemovedSnapshot;
  $("snapshotPdf").disabled = !count;
  $("snapshotUndo").hidden = !lastRemovedSnapshot;
  put("snapshotSummary", count
    ? "Snímky: " + count + " · Jeden snímek na stránku s časem od začátku záznamu. Uložte PDF před zavřením karty."
    : "Žádné snímky k exportu.");
}
function removeSnapshot(item, index) {
  if (busy || working || current !== item || !item.snapshots[index]) return;
  const [image] = item.snapshots.splice(index, 1);
  lastRemovedSnapshot = { image, index };
  item.pdfExported = false;
  put("msg", "");
  updateSnapshotResult();
  renderSnapshotReview();
  const buttons = $("snapshotGrid").querySelectorAll(".snapshot-remove");
  (buttons[Math.min(index % snapshotsPerPage, buttons.length - 1)] || $("snapshotUndo")).focus();
}
function renderSnapshotReview() {
  clearSnapshotGrid();
  if (!$("snapshotReview").open || !current) return;
  const item = current, images = item.snapshots, total = images.length;
  snapshotPage = Math.max(0, Math.min(snapshotPage, Math.ceil(total / snapshotsPerPage) - 1));
  const first = snapshotPage * snapshotsPerPage;
  const last = Math.min(first + snapshotsPerPage, total);
  $("snapshotPager").hidden = total <= snapshotsPerPage;
  $("snapshotPrev").disabled = first === 0;
  $("snapshotNext").disabled = last >= total;
  put("snapshotPage", total ? (first + 1) + "–" + last + " z " + total : "");
  const fragment = document.createDocumentFragment();
  for (let index = first; index < last; index++) {
    const image = images[index], stamp = time(image.at);
    const card = $("snapshotCardTemplate").content.firstElementChild.cloneNode(true);
    const thumb = card.querySelector("img"), button = card.querySelector(".snapshot-remove");
    const url = URL.createObjectURL(image.blob);
    snapshotUrls.push(url);
    thumb.src = url;
    thumb.alt = "Snímek v čase " + stamp;
    card.querySelector(".snapshot-time").textContent = stamp;
    button.setAttribute("aria-label", "Smazat snímek v čase " + stamp);
    button.onclick = () => removeSnapshot(item, index);
    fragment.append(card);
  }
  $("snapshotGrid").append(fragment);
}
$("snapshotReview").ontoggle = renderSnapshotReview;
$("snapshotPrev").onclick = () => {
  if (busy || working) return;
  snapshotPage--;
  renderSnapshotReview();
};
$("snapshotNext").onclick = () => {
  if (busy || working) return;
  snapshotPage++;
  renderSnapshotReview();
};
$("snapshotUndo").onclick = () => {
  if (busy || working || !current || !lastRemovedSnapshot) return;
  const { image, index } = lastRemovedSnapshot;
  current.snapshots.splice(index, 0, image);
  current.pdfExported = false;
  lastRemovedSnapshot = null;
  snapshotPage = Math.floor(index / snapshotsPerPage);
  put("msg", "");
  updateSnapshotResult();
  renderSnapshotReview();
  $("snapshotGrid").querySelectorAll(".snapshot-remove")[index % snapshotsPerPage]?.focus();
};

function show(file, name, key, snapshots = [], pdfExported = false) {
  const sameSnapshots = current?.snapshots === snapshots;
  if (!sameSnapshots) resetSnapshotReview();
  if (current) URL.revokeObjectURL(current.url);
  const url = URL.createObjectURL(file);
  current = { file, name, key, url, snapshots, pdfExported };
  updateSnapshotResult();
  if (sameSnapshots) renderSnapshotReview();
  $("download").href = $("preview").src = url;
  $("download").download = name;
  $("preview").style.height = name.endsWith("-video.webm") ? "auto" : "58px";
  put("title", "Záznam · " + fmt(file.size));
  $("result").hidden = false;
  put("msg", "");
}
function task(id, run) {
  $(id).onclick = async () => {
    if (working || busy || !current) return;
    working = true;
    $("start").disabled = true;
    $("recovery").inert = true;
    $(id).disabled = true;
    put("msg", "Pracuji…");
    try {
      await run(current);
    } catch (e) {
      put(
        "msg",
        e.name === "AbortError"
          ? "Zrušeno."
          : "Operace se nezdařila. " + e.message,
      );
    } finally {
      working = false;
      $("start").disabled = false;
      $("recovery").inert = false;
      $(id).disabled = false;
    }
  };
}
task("save", async (item) => {
  const dest = await showSaveFilePicker({ suggestedName: item.name });
  const out = await dest.createWritable();
  await item.file.stream().pipeTo(out);
  const file = await dest.getFile();
  if (file.size !== item.file.size) throw Error("Nesouhlasí velikost souboru.");
  if (item.key) {
    await dir.removeEntry(item.key);
    show(file, item.name, null, item.snapshots, item.pdfExported);
    await list();
    await quota();
  }
  put("msg", "Uloženo · " + file.name);
});
function dl(blob, ext, suffix = "") {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = current.name.slice(0, -5) + suffix + "." + ext;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}
task("snapshotPdf", async (item) => {
  if (!item.snapshots.length) return;
  dl(screenshotPdf(item.snapshots), "pdf", "-snimky");
  item.pdfExported = true;
  put("msg", "PDF je připraveno.");
});
async function pcm(file) {
  if (file.size > 500e6)
    throw Error("Pro soubory nad 500 MB použijte externí převod.");
  const ctx = new OfflineAudioContext(1, 1, 16000),
    buf = await ctx.decodeAudioData(await file.arrayBuffer());
  const mono = buf.getChannelData(0);
  if (buf.numberOfChannels > 1) {
    const r = buf.getChannelData(1);
    for (let i = 0; i < mono.length; i++) mono[i] = (mono[i] + r[i]) / 2;
  }
  return mono;
}
task("wav", async ({ file }) => {
  const samples = await pcm(file),
    len = samples.length * 2,
    b = new DataView(new ArrayBuffer(44 + len));
  for (const [offset, str] of [
    [0, "RIFF"],
    [8, "WAVEfmt "],
    [36, "data"],
  ])
    for (let i = 0; i < str.length; i++)
      b.setUint8(offset + i, str.charCodeAt(i));
  for (const [off, x] of [
    [4, len + 36],
    [16, 16],
    [24, 16000],
    [28, 32000],
    [40, len],
  ])
    b.setUint32(off, x, true);
  for (const [off, x] of [
    [20, 1],
    [22, 1],
    [32, 2],
    [34, 16],
  ])
    b.setUint16(off, x, true);
  for (let i = 0; i < samples.length; i++)
    b.setInt16(44 + 2 * i, Math.max(-1, Math.min(1, samples[i])) * 32767, true);
  dl(new Blob([b], { type: "audio/wav" }), "wav");
  put("msg", "WAV je připraven.");
});
if (!offline) {
  navigator.serviceWorker?.register("./sw.js").catch(() => {});
  Promise.all(
    ["index.html", "app.js", "wtfpl-badge.svg"].map(async (path) => {
      const response = await fetch(path);
      if (!response.ok) throw Error(path);
      return response.text();
    }),
  )
    .then(([html, js, badge]) => {
      const page = html
        .replace('src="wtfpl-badge.svg"', () => 'src="data:image/svg+xml,' + encodeURIComponent(badge) + '"')
        .replace(/<link[^>]+>/g, "")
        .replace(/@font-face\s*\{[^}]*\}/g, "")
        .replace(
          '<script src="app.js"></script>',
          () =>
            "<script>" +
            js.replaceAll("</script>", "<\\/script>") +
            "</script>",
        );
      $("offline").href = URL.createObjectURL(
        new Blob([page], { type: "text/html" }),
      );
    })
    .catch(() => ($("offline").hidden = true));
} else {
  $("offline").hidden = true;
  $("header-help").href = $("help").href = "https://zaznamnik.manena.info/jak-to-funguje/";
}
init();

// Keep the heading's original width while the letters change places.
const logo = $("logo");
logo.onclick = async () => {
  if (logo.dataset.playing) return;
  logo.dataset.playing = "true";
  const word = $("word");
  const layer = document.createElement("span");
  layer.className = "logo-layer";
  word.append(layer);
  word.classList.add("revealing");
  try {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches || !layer.animate) {
      layer.textContent = "Maník";
      await new Promise(resolve => setTimeout(resolve, 1500));
      return;
    }
    const letters = Array.from("Záznamník", char => {
      const span = document.createElement("span");
      span.textContent = char;
      layer.append(span);
      return span;
    });
    const origin = letters.map(el => el.getBoundingClientRect().left);
    const order = [5, 4, 6, 7, 8];
    letters[5].textContent = "M";
    layer.replaceChildren(...order.map(index => letters[index]));
    const targets = letters.map(el => el.getBoundingClientRect().left);
    layer.replaceChildren(...letters);
    const animations = letters.map((el, i) => {
      const left = el.getBoundingClientRect().left;
      const at = (x, y = 0) => 'translate(' + (x - left) + 'px,' + y + 'em)';
      const home = { transform: at(origin[i]), opacity: 1 };
      const timing = { duration: 2300, fill: "both" };
      if (!order.includes(i)) {
        const gone = { transform: at(origin[i], -.18), opacity: 0 };
        return el.animate([home, {...gone, offset: .1}, {...gone, offset: .9}, home], timing);
      }
      const away = { transform: at(targets[i]) };
      const arc = { transform: at((origin[i] + targets[i]) / 2,
        i === 5 ? -.4 : i === 4 ? .35 : 0), easing: "ease-out" };
      return el.animate([
        home, {...home, offset: .07, easing: "ease-in"},
        {...arc, offset: .18}, {...away, offset: .29},
        {...away, offset: .71, easing: "ease-in"},
        {...arc, offset: .82}, {...home, offset: .93}, home
      ], timing);
    });
    await Promise.all(animations.map(animation => animation.finished));
  } finally {
    layer.remove();
    word.classList.remove("revealing");
    delete logo.dataset.playing;
  }
};
