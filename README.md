# ism-coming-soon

Frame-accurate synchronized video & animation across unlimited screens - like a shared clock for browsers. Uses precise UTC time to show the same frame on every device, even offline from a USB stick. Ideal for digital signage, video walls, stadiums, malls, ads and announcements on any phone, tablet, PC or smart panel.

![License: Custom - All Rights Reserved](https://img.shields.io/badge/License-Custom_All_Rights_Reserved-blue.svg)

🔗 **Live Demo:** https://ismdevteam.github.io/ism-coming-soon/

🔗 **ISM-HSL Web Editor** https://ismdevteam.github.io/ism-coming-soon/ism-hls-web-editor.html

🔗 **HTML (single-file controller + embedded frames, frame-accurate)** https://ismdevteam.github.io/ism-coming-soon/ism-hls-demo1.html

![Screenshot](screenshot.png)

## Features

- Classic Matrix digital rain (katakana, digits and symbols) with glowing trails
- Circular ISM logos (64×64) falling down the screen like Matrix characters
- Embedded base64 logo - everything lives in one `index.html`, no external assets
- Neon "COMING SOON" overlay linking to [ism-coming-soon](https://github.com/ismdevteam/ism-coming-soon)
- Automatic footer showing the current domain (or `#domain` override when embedded) and year
- 3-layer film composition (soft Matrix rain, mesh-warped water-drop ISM logos with blue trails, slow letterbox bars, zooming single-line titles with exponential defocus staggered across title and domain footer), UTC-synced 1-minute loop (via [World Time API by Time.Now](https://time.now)) with lookahead scheduling and dual SMPTE timecode readouts and 56s auto-reload
- Deterministic UTC-minute seeded rain (Matrix streams and ISM water drops use the UTC loop start as seed, so every screen shows the same drop pattern regardless of refresh rate or mid-minute join)
- YouTube-style fullscreen toggle button (bottom-right corner) or F key on desktop; gracefully hides where unsupported
- Pure HTML/CSS/JavaScript - no dependencies, no build step
- Responsive: adapts to window size

## Usage

Open `index.html` directly in any browser, or serve the folder with any static web server.

### Testing locally

Clone the repository and start a local web server:

```sh
git clone https://github.com/ismdevteam/ism-coming-soon
cd ism-coming-soon
python3 -m http.server 8080
```

Then open `http://localhost:8080` in your browser. You should see the Matrix-style rain animation with falling ISM logos and the "COMING SOON" message.

To stop the server, press `Ctrl+C` in the terminal.

Any other static file server works too, for example:

```sh
npx serve .
# or
php -S localhost:8080
```

## Deployment

Drop `index.html` on any static hosting (GitHub Pages, nginx, Netlify, etc.) - that's all it needs.

## Offline / USB copy

Everything lives in a single file. To run the animation offline (for example, from a USB flash drive at an event or on a smart panel without internet):

1. Copy [`index.html`](index.html) to your USB drive or local folder.
2. Open it in any modern browser — no server required.

[`usb-offline.html`](usb-offline.html) is a convenience symlink that points to the same [`index.html`](index.html). You can copy either file; both contain the full self-contained code.

## Use on your own domain (keep it in sync automatically)

If you host the page on another static host (no PHP required) and want it to always show the latest GitHub Pages version without manual copy-pasting, use the wrapper [`ismsynchroad.html`](ismsynchroad.html). It embeds the live GitHub Pages site in a full-viewport iframe and appends your domain as a `#hostname` hash, so the footer shows your domain (for example, `your-domain.example (c) 2026`) instead of `ismdevteam.github.io`.

### No-JS and in-app browser (Telegram) fallback

Because the animation itself requires JavaScript, an iframe inside `<noscript>` would only render a blank black screen. The wrapper therefore shows a styled **Open Externally** message with a direct link to `https://ismdevteam.github.io/ism-coming-soon/` when:

- JavaScript is disabled (`<noscript>`), or
- An in-app WebView (such as Telegram's) blocks or hangs the external iframe for more than 5 seconds.

Copy [`ismsynchroad.html`](ismsynchroad.html) to your host as `index.html` (or serve it directly):

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Coming soon!</title>
  <style>
    html, body { margin: 0; padding: 0; height: 100%; background: #000; overflow: hidden; }
    iframe { display: block; width: 100%; height: 100%; border: 0; }
    #fallback {
      display: none;
      height: 100%;
      box-sizing: border-box;
      padding: 2rem 1.5rem;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      font-family: "Courier New", monospace;
      color: #0f0;
      text-shadow: 0 0 10px #0a0;
    }
    #fallback h1 { font-size: 1.4rem; letter-spacing: 0.15em; margin: 0 0 1rem; }
    #fallback p { color: #7f7; line-height: 1.5; max-width: 34rem; margin: 0.5rem 0; }
    #fallback a.open-btn {
      display: inline-block;
      margin: 1.2rem 0 0.8rem;
      padding: 0.85rem 1.4rem;
      border: 1px solid #0f0;
      border-radius: 4px;
      color: #0f0;
      text-decoration: none;
      font-weight: bold;
      letter-spacing: 0.08em;
      box-shadow: 0 0 14px rgba(0, 255, 0, 0.25);
    }
    #fallback a.url { color: #9f9; font-size: 0.85rem; word-break: break-all; }
  </style>
  <noscript>
    <style>
      #landing { display: none !important; }
      #fallback { display: flex !important; }
    </style>
  </noscript>
</head>
<body>
  <iframe id="landing" title="Coming soon" allowfullscreen allow="fullscreen"></iframe>

  <div id="fallback">
    <h1>COMING SOON</h1>
    <p>JavaScript is disabled or blocked in this in-app browser, so the live animation cannot play here. Please open the page in your external browser:</p>
    <a class="open-btn" href="https://ismdevteam.github.io/ism-coming-soon/" target="_blank" rel="noopener">OPEN EXTERNALLY</a>
    <p><a class="url" href="https://ismdevteam.github.io/ism-coming-soon/" target="_blank" rel="noopener">https://ismdevteam.github.io/ism-coming-soon/</a></p>
    <p>In Telegram, tap the <b>menu (&#8943; / Share) &rarr; "Open in Browser" / "Open in Safari"</b>, or long-press the link above to copy the URL.</p>
  </div>

  <script>
    (function () {
      var frame = document.getElementById('landing');
      var fallback = document.getElementById('fallback');
      var loaded = false;

      // Fallback if an in-app WebView hangs or blocks the external iframe
      var timer = setTimeout(function () {
        if (!loaded) {
          frame.style.display = 'none';
          fallback.style.display = 'flex';
        }
      }, 5000);

      frame.addEventListener('load', function () {
        loaded = true;
        clearTimeout(timer);
      });

      frame.src = 'https://ismdevteam.github.io/ism-coming-soon/#' + encodeURIComponent(location.hostname);
    })();
  </script>
</body>
</html>
```

Note: search engines and social previews see only the outer HTML shell with an iframe. Client-side `fetch()` of the GitHub Pages URL does not work because GitHub Pages does not send CORS headers.

## License & Authorship

This project is licensed under the **ISM Author's Custom License (Source-Available / All Rights Reserved)** — see the [LICENSE](LICENSE) file for full terms.

- **Authors & Copyright Holders:** Ilia Sokolov ([ismdevteam](https://github.com/ismdevteam)) — `sokoloviv@icloud.com`, `ismdevteam@gmail.com` — and Ilya Morozov — `ismdevteam@gmail.com`
- **Method Authorship:** The USB-offline + shared UTC wall-clock synchronization method (distributed genlock for browsers) is the original invention of Ilia Sokolov and Ilya Morozov. All rights to the method, including any present or future patent rights, are reserved.
- **Permissions:** You may view the source code on GitHub and run the hosted live demo for personal, non-commercial evaluation. Copying, modification, redistribution, or commercial/production use requires prior written permission from the authors.
