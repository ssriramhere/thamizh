// Piper Tamil in the browser, for the voice test page.
//
// Voices: tinisoft/piper-ta_IN-rasa_female-medium and tinisoft/piper-ta_IN-rasa_male-medium
// (CC BY 4.0), trained on AI4Bharat's Rasa dataset. Text becomes phonemes with eSpeak NG's
// Tamil voice ("ta"), compiled to WebAssembly in @diffusionstudio/piper-wasm. The model runs in
// ONNX Runtime Web on one thread. The model file is kept in Cache Storage after the first download.
//
// Word timing: a Piper model outputs only audio. Before starting the model, this file adds one
// output to its graph, "/Ceil_output_0", the number of audio frames the model gives each phoneme
// (256 samples a frame). The weights are unchanged; the edit happens in the reader's browser.
(function (root) {
  "use strict";
  const ORT = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/";
  const PHON = "https://cdn.jsdelivr.net/npm/@diffusionstudio/piper-wasm@1.0.0/build/";
  // Pinned to one revision of each voice, so a later upload can't change the voice unannounced.
  const VOICES = {
    female: { repo: "tinisoft/piper-ta_IN-rasa_female-medium", rev: "89e15edafc8b31e66ddf25f2adbe3bd3f20a9496", file: "ta_IN-rasa_female-medium" },
    male: { repo: "tinisoft/piper-ta_IN-rasa_male-medium", rev: "0b041f8e882b1e6f41f427169be25bcb0e94f352", file: "ta_IN-rasa_male-medium" },
  };
  const SR = 22050, HOP = 256, MODEL_MB = 61, DUR = "/Ceil_output_0";
  // Phoneme ids that end a word: ^ $ space and punctuation (from the voices' phoneme_id_map).
  const BREAK = new Set([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]);
  const url = (v, ext) => `https://huggingface.co/${VOICES[v].repo}/resolve/${VOICES[v].rev}/${VOICES[v].file}${ext}`;
  const loaded = {}; let phon = null, ortReady = null, busy = Promise.resolve();

  function script(src) {
    return new Promise((ok, no) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = () => no(new Error("could not load " + src)); document.head.appendChild(s); });
  }
  async function cached(key, src, progress, mb) {
    let cache = null;
    try { cache = await caches.open(key); const hit = await cache.match(src); if (hit) return new Uint8Array(await hit.arrayBuffer()); } catch (e) { cache = null; }
    const r = await fetch(src); if (!r.ok) throw new Error("could not download " + src);
    const total = +r.headers.get("content-length") || mb * 1048576, reader = r.body.getReader(), parts = []; let got = 0;
    for (;;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); got += value.length; progress && progress(got, total); }
    const bytes = new Uint8Array(got); let at = 0; parts.forEach(p => { bytes.set(p, at); at += p.length; });
    try { cache && await cache.put(src, new Response(bytes, { headers: { "Content-Type": "application/octet-stream" } })); } catch (e) {}
    return bytes;
  }
  const key = v => "piper-" + v + "-" + VOICES[v].rev.slice(0, 8);
  async function isCached(v) { try { return !!(await (await caches.open(key(v))).match(url(v, ".onnx"))); } catch (e) { return false; } }

  // ---- add the duration output to the ONNX graph (protobuf, edited in place) ----
  function readVarint(b, i) { let n = 0, s = 1; for (;;) { const x = b[i++]; n += (x & 127) * s; if (x < 128) return [n, i]; s *= 128; } }
  function varint(n) { const o = []; while (n > 127) { o.push((n % 128) | 128); n = Math.floor(n / 128); } o.push(n); return o; }
  function addDurationOutput(model) {
    const name = new TextEncoder().encode(DUR);
    // ValueInfoProto { name: DUR, type: TypeProto { tensor_type { elem_type: FLOAT } } }
    const info = [0x0a, ...varint(name.length), ...name, 0x12, 4, 0x0a, 2, 0x08, 1];
    const extra = Uint8Array.from([0x62, ...varint(info.length), ...info]); // GraphProto.output, field 12
    let i = 0;
    while (i < model.length) {
      const [tag, j] = readVarint(model, i), field = Math.floor(tag / 8), wire = tag % 8;
      if (wire === 2) {
        const [len, k] = readVarint(model, j);
        if (field === 7) { // ModelProto.graph
          const head = Uint8Array.from([0x3a, ...varint(len + extra.length)]);
          const out = new Uint8Array(i + head.length + len + extra.length + (model.length - k - len));
          out.set(model.subarray(0, i), 0); out.set(head, i); out.set(model.subarray(k, k + len), i + head.length);
          out.set(extra, i + head.length + len); out.set(model.subarray(k + len), i + head.length + len + extra.length);
          return out;
        }
        i = k + len;
      } else if (wire === 0) i = readVarint(model, j)[1];
      else if (wire === 1) i = j + 8;
      else if (wire === 5) i = j + 4;
      else throw new Error("unexpected protobuf wire type " + wire);
    }
    throw new Error("no graph in the model");
  }

  // ---- eSpeak NG phonemes ----
  async function phonemizer() {
    return phon || (phon = (async () => {
      if (!root.createPiperPhonemize) await script(PHON + "piper_phonemize.js");
      const lines = [];
      const m = await root.createPiperPhonemize({ print: d => lines.push(d), printErr: () => {}, locateFile: f => PHON + f.split("/").pop() });
      return text => { lines.length = 0; m.callMain(["-l", "ta", "--input", JSON.stringify([{ text }]), "--espeak_data", "/espeak-ng-data"]);
        const r = lines.map(l => JSON.parse(l)); return { ids: r.flatMap(x => x.phoneme_ids), phonemes: r.flatMap(x => x.phonemes) }; };
    })().catch(e => { phon = null; throw e; }));
  }

  function load(voice, progress) {
    return loaded[voice] || (loaded[voice] = (async () => {
      if (!ortReady) ortReady = (async () => { if (!root.ort) await script(ORT + "ort.wasm.min.js"); root.ort.env.wasm.wasmPaths = ORT; root.ort.env.wasm.numThreads = 1; })();
      await ortReady; await phonemizer();
      const cfg = await (await fetch(url(voice, ".onnx.json"))).json();
      const bytes = addDurationOutput(await cached(key(voice), url(voice, ".onnx"), progress, MODEL_MB));
      const session = await root.ort.InferenceSession.create(bytes, { executionProviders: ["wasm"] });
      return { session, cfg };
    })().catch(e => { loaded[voice] = null; throw e; }));
  }

  // text: the passage as one string. nwords: the words on the page, to check the timing against.
  // Returns { audio (Float32Array at 22,050 Hz), len (s), times: [[word, start, end], ...], phonemes }.
  function speak(text, voice, nwords) {
    const job = busy.then(async () => {
      const { session, cfg } = await load(voice), toIds = await phonemizer();
      const p = toIds(text), ort = root.ort, inf = cfg.inference;
      const out = await session.run({
        input: new ort.Tensor("int64", BigInt64Array.from(p.ids.map(BigInt)), [1, p.ids.length]),
        input_lengths: new ort.Tensor("int64", BigInt64Array.from([BigInt(p.ids.length)]), [1]),
        scales: new ort.Tensor("float32", Float32Array.from([inf.noise_scale, inf.length_scale, inf.noise_w]), [3]),
      });
      const audio = out.output.data, dur = out[DUR].data, sec = HOP / SR, spans = [];
      let at = 0, inWord = false;
      p.ids.forEach((id, i) => {
        const n = dur[i] * sec;
        if (BREAK.has(id)) inWord = false;
        else if (id !== 0) { if (!inWord) { spans.push([at, at]); inWord = true; } spans[spans.length - 1][1] = at + n; }
        at += n;
      });
      const times = spans.length === nwords ? spans.map((s, i) => [i, s[0], s[1]]) : [];
      return { audio, len: audio.length / SR, times, phonemes: p.phonemes.join("") };
    });
    busy = job.catch(() => {});
    return job;
  }

  root.PiperTa = { load, speak, isCached, addDurationOutput, SR, MODEL_MB, VOICES };
  if (typeof module !== "undefined") module.exports = root.PiperTa;
})(typeof window !== "undefined" ? window : globalThis);
