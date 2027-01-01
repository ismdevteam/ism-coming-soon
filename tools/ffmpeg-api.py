#!/usr/bin/env python3
"""ffmpeg-api — tiny HTTP service for the ISM-HLS Web Editor (advanced).

Endpoints:
  GET  /            -> "ok" (health check)
  POST /hlsismp     -> body: .hlsismp intermediate ZIP (src/frame_*.jpg +
                       audio/frame_*.wav [+ index.html + project.json +
                       tools/...]). Builds the FINAL compact MP4 package:
                         src/frame_*.jpg -> seg/seg_NNNN.mp4
                           (video-only H.264 main, 24 frames per segment)
                         audio/frame_*.wav -> audio/frame_NNNN.mp4
                           (AAC 48 kHz 160k, faststart)
                       and returns index.html + project.json + seg/*.mp4 +
                       audio/*.mp4 only (JPEG/WAV build inputs are removed).

CORS is open (Access-Control-Allow-Origin: *) so any editor origin works.

Usage:  python3 ffmpeg-api.py [port] [bind]
        python3 ffmpeg-api.py 7777 127.0.0.1     (default)

Requires: ffmpeg (with libx264 and aac) in PATH.
"""
import io
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FPS = 24
MAX_BODY = 4 * 1024 * 1024 * 1024  # 4 GB safety cap


def _conv_video_segment(src_dir, start, count, dst):
    crf = os.environ.get('HLSISMP_CRF', '21')
    cmd = [
        'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
        '-framerate', str(FPS), '-start_number', str(start),
        '-i', os.path.join(src_dir, 'frame_%04d.jpg'),
        '-frames:v', str(count),
        '-c:v', 'libx264', '-preset', 'medium', '-crf', crf,
        '-vf', 'format=yuv420p', '-profile:v', 'main',
        '-g', str(FPS), '-keyint_min', str(FPS), '-sc_threshold', '0',
        '-an', '-movflags', '+faststart', dst,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.isfile(dst) or os.path.getsize(dst) < 300:
        raise RuntimeError('ffmpeg video segment failed for %s: %s' % (dst, (r.stderr or '')[-800:]))


def _conv_audio(src, dst):
    abit = os.environ.get('HLSISMP_ABIT', '160k')
    cmd = [
        'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
        '-i', src,
        '-c:a', 'aac', '-b:a', abit, '-ar', '48000', '-ac', '2',
        '-movflags', '+faststart', dst,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.isfile(dst) or os.path.getsize(dst) < 200:
        raise RuntimeError('ffmpeg audio failed for %s: %s' % (src, (r.stderr or '')[-800:]))


def build_mp4_package(workdir):
    src = os.path.join(workdir, 'src')
    aud = os.path.join(workdir, 'audio')
    if not os.path.isdir(src):
        raise RuntimeError('package has no src/ frame folder')
    frames = sorted(f for f in os.listdir(src) if f.startswith('frame_') and f.lower().endswith('.jpg'))
    if not frames:
        raise RuntimeError('no src/frame_*.jpg files in package')

    segdir = os.path.join(workdir, 'seg')
    os.makedirs(segdir, exist_ok=True)
    seg_count = (len(frames) + FPS - 1) // FPS
    jobs = []
    for i in range(seg_count):
        start = i * FPS + 1
        count = min(FPS, len(frames) - i * FPS)
        out = os.path.join(segdir, 'seg_%04d.mp4' % (i + 1))
        jobs.append((_conv_video_segment, (src, start, count, out)))

    audio_count = 0
    if os.path.isdir(aud):
        for f in sorted(os.listdir(aud)):
            if f.startswith('frame_') and f.lower().endswith('.wav'):
                out = os.path.join(aud, f[:-4] + '.mp4')
                jobs.append((_conv_audio, (os.path.join(aud, f), out)))
                audio_count += 1

    workers = max(2, min(8, (os.cpu_count() or 4)))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(lambda j: j[0](*j[1]), jobs))

    # Remove build inputs so only final MP4 media ships.
    shutil.rmtree(src, ignore_errors=True)
    if os.path.isdir(aud):
        for f in list(os.listdir(aud)):
            if f.lower().endswith('.wav'):
                os.unlink(os.path.join(aud, f))
    return seg_count, audio_count


class Handler(BaseHTTPRequestHandler):
    server_version = 'ffmpeg-api/1.2'

    def log_message(self, fmt, *args):
        sys.stderr.write('%s - %s\n' % (self.address_string(), fmt % args))

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def _reply(self, code, body=b'', ctype='text/plain'):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._reply(204)

    def do_GET(self):
        if self.path.split('?')[0] in ('/', '/health'):
            self._reply(200, b'ok')
        else:
            self._reply(404, b'unknown path')

    def do_POST(self):
        if self.path.split('?')[0] != '/hlsismp':
            self._reply(404, b'unknown path')
            return
        try:
            length = int(self.headers.get('Content-Length') or 0)
            if length <= 0 or length > MAX_BODY:
                self._reply(400, b'bad content length')
                return
            data = self.rfile.read(length)
            workdir = tempfile.mkdtemp(prefix='hlsismp-')
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    z.extractall(workdir)
                nseg, naudio = build_mp4_package(workdir)
                buf = io.BytesIO()
                with zipfile.ZipFile(io.BytesIO(data)) as zin, \
                     zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zout:
                    # Final package: index.html + project.json + MP4 media.
                    for name in ('index.html', 'project.json'):
                        try:
                            zout.writestr(name, zin.read(name))
                        except KeyError:
                            pass
                    for sub in ('seg', 'audio'):
                        d = os.path.join(workdir, sub)
                        if os.path.isdir(d):
                            for f in sorted(os.listdir(d)):
                                if f.lower().endswith('.mp4'):
                                    zout.write(os.path.join(d, f), sub + '/' + f)
                self._reply(200, buf.getvalue(), 'application/zip')
                sys.stderr.write('built %d video segments + %d audio mp4s (%d bytes in, %d bytes out)\n'
                                 % (nseg, naudio, length, buf.tell()))
            finally:
                shutil.rmtree(workdir, ignore_errors=True)
        except RuntimeError as e:
            self._reply(422, str(e).encode())
        except Exception as e:
            self._reply(500, ('error: %s' % e).encode())


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 7777
    bind = sys.argv[2] if len(sys.argv) > 2 else '127.0.0.1'
    if shutil.which('ffmpeg') is None:
        sys.exit('ffmpeg not found in PATH')
    httpd = ThreadingHTTPServer((bind, port), Handler)
    sys.stderr.write('ffmpeg-api listening on %s:%d (ffmpeg: %s)\n'
                     % (bind, port, shutil.which('ffmpeg')))
    httpd.serve_forever()


if __name__ == '__main__':
    main()
