# ism-coming-soon

A single-file "Coming soon" landing page with a [unimatrix](https://github.com/will8211/unimatrix)-style Matrix rain animation and falling ISM logos, rendered on an HTML5 canvas.

![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)

🔗 **Live Demo:** https://ismdevteam.github.io/ism-coming-soon/

![Screenshot](screenshot.png)

## Features

- Classic Matrix digital rain (katakana, digits and symbols) with glowing trails
- ISM logos (64×64) falling down the screen like Matrix characters
- Embedded base64 logo - everything lives in one `index.html`, no external assets
- Neon "COMING SOON" overlay linking to [github.com/ismdevteam](https://github.com/ismdevteam)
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

## License

This project is licensed under the GNU General Public License v3.0 - see the [LICENSE](LICENSE) file for details.
