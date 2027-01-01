# ism-coming-soon

**HLS(ISM) / HeadLighterSYNC** — frame-accurate synchronized video across unlimited screens, scheduled against a shared UTC wall clock (distributed genlock for browsers). This repository hosts the protocol's public demos and the **ISM-HLS Web Editor** that produces ready-to-play synchronized shows.

![License: Custom - All Rights Reserved](https://img.shields.io/badge/License-Custom_All_Rights_Reserved-blue.svg)

🔗 **Live Demo:** https://ismdevteam.github.io/ism-coming-soon/

🔗 **ISM-HLS Web Editor:** https://ismdevteam.github.io/ism-coming-soon/ism-hls-web-editor.html

🔗 **HTML (single-file player, frame-accurate):** https://ismdevteam.github.io/ism-coming-soon/ism-hls-demo1.html

🔗 **Protocol description & spec:** [ismdevteam/ism-hls](https://github.com/ismdevteam/ism-hls)

![Screenshot](screenshot.png)

## What HLS(ISM) is

Every screen that opens a rendered player derives the **same timeline from the same wall clock** — no sync cables, no genlock hardware, no "3, 2, 1". Each player:

1. **Syncs its clock** against an internet time source ([time.now](https://time.now)) with RTT/2 compensation. A network offset is trusted only after **3 successful fetches agreeing within 50 ms** — attempts retry every 1 s until they succeed, each attempt aborts after 8 s, and samples with a round trip over 2 s are distrusted (their estimate can be off by seconds). The validated net-vs-OS difference (**drift**) is remembered in **four stores — localStorage, a cookie, sessionStorage and IndexedDB — with a 6-hour TTL**, and only that remembered value is ever used for the OS fallback. On boot with a stored drift the sync spinner shows **green** and only 3 attempts are made before the show starts on the remembered drift; without one the spinner is **amber** and retries continue for as long as it takes (turning **red after 45 s** as a trouble hint). The page is never reloaded (a reload would drop fullscreen). After locking, small corrections (<40 ms) track every poll while large corrections need two consecutive agreeing samples, and the clock re-checks periodically (every 4 / 16 / 32 s in seconds mode, or 1 / 2 / 4 bars in beats mode, configurable). An OS-clock-only mode works fully offline at reduced accuracy; an optional warning is shown if the time source is required but unreachable.
2. **Computes its position** as a pure function of UTC time: the show occupies fixed-duration slots on a continuous epoch-aligned grid (anchors: UTC minute boundary, UTC second boundary, or local start). Short shows repeat every `ceil(duration)` seconds with no dead time; long shows every `ceil(duration/1 min)` minutes.
3. **Displays frames, not video.** A show is a sequence of JPEG frames at 24 fps (a frame index is a pure function of elapsed time), so no video decoder is needed, seeking is instant, and a 1-frame drift is corrected within one frame — any device shows the same frame at the same moment.
4. **Plays sound in sync.** During rendering, clip audio is cut on the same 24 fps grid as the frames — one slice per frame — using the **ism-audio-timestretcher** splice algorithm. Each slice is exported as an extended `pre | slice | post` region and the player schedules one BufferSource per region at its exact frame time (120 ms lookahead on the WebAudio clock); linear anti-click fades sit at the region edges and overlapping regions simply sum on the master bus at 0.9 gain. No doubles, no FX:

   ```
   fade-in |← pre offset →|  slice = 1/24 s frame audio  |← post offset →| fade-out
   ```

   The five splice values (pre offset, post offset, anti-click fade, loop next-pass offset, outgoing fade-out) are configured in **File → Project Settings → Audio** (defaults 15 / 0 / 7.5 / 3 / 3 ms), stored in the project file, and baked into every render. When a slice is shorter than its frame slot (e.g. audio slower than the project BPM) it loops with the crossfade formed by the two loop values. The original loop BPM is the project BPM.

   The WebAudio graph is built resiliently: the gain channels are always verified against the live `AudioContext` and rebuilt if the context was (re)created or resumed after a user gesture, so enabling audio from the settings panel starts the sound immediately — no page reload needed.

Because synchronization is a function of the wall clock — not of the network — the same files run from a USB stick or a local folder with no connectivity at all.

## The editor (ism-hls-web-editor.html)

A single-file desktop web app (no install, no build step) that covers the whole workflow. **Current version: v0.9.40.**

- **Import** pictures and video clips, arrange the playlist, trim clips (with Set-from-playhead / Reset buttons), set per-clip play count, zoom/pan/colour.
- **Project settings**: title, BPM, timeline mode (seconds/beats), beat snapping, **loop anchor** (when screens start the show), **sync source** (time.now with OS fallback / time.now only / OS clock only) and **re-sync interval** (4 / 16 / 32 s in seconds mode, 1 / 2 / 4 bars in beats mode; 16 s / 2 bars by default). **Audio** opens an embedded ism-audio-timestretcher popup — waveform of the spliced master, transport, all five splice values with per-row reset, live debounced recompute through the exact render path, *Save to project*, and Export/Import of `.tspreset.json` presets (compatible with the standalone timestretcher).
- **Render** to:
  - **HTML (single-file)** — one portable `.html` with all frames (and audio) embedded as base64; works offline from `file://` or USB.
  - **HLSISM package (`.hlsism`)** — a ZIP (`index.html` + `src/frame_*.jpg` + `audio/frame_*.wav` + `project.json`); lightweight and re-openable in the editor.
  - **HLSISM MP4 package (`.hlsismp`)** — the compact production format: video as H.264 MP4 segments (one segment per 24 frames) plus AAC 48 kHz audio slices, converted from the captured frames by the bundled FFmpeg API service (`tools/ffmpeg-api.py`, set its address in Edit → Preferences) or locally with `tools/make-mp4s.sh`. The render is blocked with an alert until the API answers, and the editor learns from past renders to show **elapsed and statistics-based remaining time** for every stage.
  - MP4/WebM, APNG and GIF for debug/preview only (they do not play in UTC sync).
- Frame scale **and** quality sliders per render (both default 100%, settable in Edit → Preferences).
- **Debug controllers** (Edit → Preferences, off by default): rendered players then embed a debug settings panel — metronome, BPM, timeline mode, snap, loop anchor, sync source, re-sync interval and all five splice values, each row with a reset-to-render-time button; anchor/source/interval/splice changes apply live without reloading.
- Player JSON is emitted in bounded chunks, so renders of any length (tested to thousands of frames) no longer hit browser string-length limits.

## The rendered player

- Shows a colour-coded spinner while loading/syncing — **green** when starting on a stored drift, **amber** while syncing, **red** after 45 s of unsuccessful sync — then joins the show exactly on time. No text is shown, so the player stays language-neutral.
- Moving the mouse/touch reveals a status readout (frame, beat clock, UTC, buffering) and a single large **sound on/off icon** (🔇/🔊, top-right); both auto-hide after 3 s. When the render includes debug controllers, a **⚙ settings** icon opens the debug panel instead.
- `.hlsism` players decode frames as JPEG data; `.hlsismp` players use a WebCodecs `VideoDecoder` pipeline (decode-ahead, minimal in-house MP4 demuxer) with a `<video>`-element pool fallback where WebCodecs is unavailable.
- Tapping the screen only requests fullscreen; on iOS "Add to Home Screen" launches it chromeless.

## Repository contents

| File | What it is |
|---|---|
| [`ism-hls-web-editor.html`](ism-hls-web-editor.html) | The HLS(ISM) web editor, v0.9.40 (single file, works from GitHub Pages or locally). |
| [`tools/ffmpeg-api.py`](tools/ffmpeg-api.py) | Local FFmpeg conversion service for `.hlsismp` renders (POST zip → MP4 segments + AAC slices). |
| [`ism-hls-demo1.html`](ism-hls-demo1.html) | Rendered demo show (single-file player with embedded frames + audio). |
| [`ism-audio-timestretcher.html`](ism-audio-timestretcher.html) | Standalone Beats-mode 1/128 audio timestretcher — the reference implementation of the splice algorithm the player uses (test tool with presets, project save, WAV export). |
| [`index.html`](index.html) | Matrix-style "coming soon" animation — the first public HLS(ISM) demo (UTC-anchored 1-minute loop, deterministic seeded rain, dual SMPTE timecodes). |
| [`ismsynchroad.html`](ismsynchroad.html) | Wrapper to mirror the live site on your own domain (shows your domain in the footer, with no-JS / in-app-browser fallback). |
| [`usb-offline.html`](usb-offline.html) | Symlink to `index.html` for USB distribution. |

## Usage

Open any `.html` file directly in a browser, or serve the folder with any static web server:

```sh
git clone https://github.com/ismdevteam/ism-coming-soon
cd ism-coming-soon
python3 -m http.server 8080
```

To see sync in action, open the same rendered file on two or more devices (phones, laptops, TVs) — they show the same frame at the same moment.

## Deployment

Drop the files on any static hosting (GitHub Pages, nginx, Netlify, etc.). The editor and demos also run directly from `file://` and from a USB drive.

## License & Authorship

This project is licensed under the **ISM Author's Custom License (Source-Available / All Rights Reserved)** — see the [LICENSE](LICENSE) file for full terms.

- **Authors & Copyright Holders:** Ilia Sokolov ([ismdevteam](https://github.com/ismdevteam)) — `sokoloviv@icloud.com`, `ismdevteam@gmail.com` — and Ilya Morozov — `ismdevteam@gmail.com`
- **Method Authorship:** The HLS(ISM) / HeadLighterSYNC synchronization method — frame-accurate playback across unlimited screens scheduled against a shared UTC wall-clock timebase (distributed genlock for browsers), combined with offline-capable media delivery including USB distribution — is the original invention of Ilia Sokolov and Ilya Morozov. All rights to the method, including any present or future patent rights, are reserved.
- **Permissions:** You may view the source code on GitHub and run the hosted live demo for personal, non-commercial evaluation. Copying, modification, redistribution, or commercial/production use requires prior written permission from the authors.
