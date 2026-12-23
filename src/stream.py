"""Phát lilies.py trực tiếp ra trình duyệt (H.264, fragmented MP4)."""
from __future__ import annotations

import argparse
import collections
import multiprocessing
import os
import socket
import subprocess
import threading
import time
from concurrent.futures import ProcessPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
# Mỗi tiến trình render một nhân, tránh tranh chấp luồng BLAS.
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import imageio_ffmpeg
import pygame

import lilies

PAGE = """<!DOCTYPE html>
<meta charset="utf-8"><title>lilies live</title>
<style>
body{margin:0;background:#040203;display:flex;flex-direction:column;align-items:center}
video{height:calc(100vh - 48px);max-width:100vw;object-fit:contain}
button{margin:8px 4px;padding:6px 14px;background:#222;color:#ccc;border:0;border-radius:4px}
p{position:fixed;top:8px;margin:0;color:#ccc;font:14px sans-serif}
</style>
<video autoplay muted playsinline></video>
<p id="note"></p>
<div>
<button onclick="fetch('/pause',{method:'POST'})">Pause / Play</button>
<button onclick="fetch('/restart',{method:'POST'})">Restart</button>
</div>
<script>
const video = document.querySelector("video"), note = document.getElementById("note");
let last = 0, idle = 0;
function connect() {
  idle = 0;
  video.src = "/stream?s=__SESSION__&t=" + Date.now();
  video.play().catch(() => {});
}
// Mỗi giây: phát tiếp nếu bị dừng, đuổi kịp nếu trễ, nối lại nếu đứng hình.
setInterval(() => {
  if (document.hidden) return;
  const b = video.buffered;
  if (b.length && b.end(b.length - 1) - video.currentTime > 4) video.currentTime = b.end(b.length - 1) - 1;
  if (video.paused) video.play().catch(() => {});
  idle = video.currentTime === last ? idle + 1 : 0;
  last = video.currentTime;
  note.textContent = idle > 2 ? "Đang chờ hình... (tab mở sau cùng được xem)" : "";
  if (idle >= 6 || video.error || video.ended) connect();
}, 1000);
if (video.canPlayType('video/mp4; codecs="avc1.64001f"')) connect();
else note.textContent = "Trình duyệt này không phát được H.264, hãy dùng Chrome hoặc Edge.";
</script>
""".encode()


painter: lilies.Painter | None = None


def init_worker(width: int, height: int) -> None:
    global painter
    pygame.init()
    pygame.display.set_mode((1, 1))
    painter = lilies.Painter(width, height)


def render(seconds: float) -> bytes:
    return pygame.image.tobytes(painter.draw(seconds), "RGB")


class Live:
    def __init__(self):
        self.frame, self.number, self.viewers = b"", 0, 0
        self.paused, self.restart = False, False
        self.ready = threading.Condition()
        self.session, self.owner = 0, None  # chỉ một người xem: trang mở sau cùng

    def claim(self, session: int, connection: socket.socket) -> bool:
        with self.ready:
            if session < self.session:
                return False
            if self.owner:
                try:
                    self.owner.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
            self.session, self.owner = session, connection
            return True

    def run(self, pool: ProcessPoolExecutor, fps: int, depth: int) -> None:
        """Render trước vài khung song song, phát đúng thứ tự và đúng nhịp."""
        queue = collections.deque()
        index, due, frame = 0, time.monotonic(), b""
        while True:
            with self.ready:
                self.ready.wait_for(lambda: self.viewers > 0)
            if self.restart:
                for job in queue:
                    job.cancel()
                queue.clear()
                index, self.restart, self.paused = 0, False, False
            if not (self.paused and frame):  # pause: phát lặp khung cuối để video không bị khựng
                while len(queue) < depth:
                    queue.append(pool.submit(render, index / fps))
                    index += 1
                frame = queue.popleft().result()
            due = max(due + 1 / fps, time.monotonic() - 0.1)
            time.sleep(max(0.0, due - time.monotonic()))
            with self.ready:
                self.frame = frame
                self.number += 1
                self.ready.notify_all()


live = Live()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/":
            page = PAGE.replace(b"__SESSION__", str(time.time_ns() // 1_000_000).encode())
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        elif url.path == "/stream":
            session = parse_qs(url.query).get("s", ["0"])[0]
            if live.claim(int(session) if session.isdigit() else 0, self.connection):
                self._stream()
            else:
                self.send_error(409)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/pause":
            live.paused = not live.paused
        elif self.path == "/restart":
            live.restart = True
        else:
            self.send_error(404)
            return
        self.send_response(204)
        self.end_headers()

    def _stream(self):
        self.send_response(200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        width, height, fps, crf = self.server.video
        self.connection.settimeout(5)  # phía nhận ngừng đọc quá 5 giây thì đóng luồng
        encoder = subprocess.Popen(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
             "-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency", "-pix_fmt", "yuv420p",
             "-crf", str(crf), "-maxrate", "14M", "-bufsize", "7M", "-g", str(fps),
             "-f", "mp4", "-movflags", "frag_keyframe+empty_moov+default_base_moof",
             "-frag_duration", "200000", "-flush_packets", "1", "-"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        with live.ready:
            live.viewers += 1
            live.ready.notify_all()
        feeder = threading.Thread(target=self._feed, args=(encoder,), daemon=True)
        feeder.start()
        try:
            while chunk := encoder.stdout.read1(65536):
                self.wfile.write(chunk)
        except OSError:  # gồm cả timeout và bị tab mới thay thế
            pass
        finally:
            self.close_connection = True
            encoder.kill()
            encoder.wait()
            feeder.join()
            with live.ready:
                live.viewers -= 1

    def _feed(self, encoder: subprocess.Popen) -> None:
        seen = live.number
        try:
            while encoder.poll() is None:
                with live.ready:
                    if not live.ready.wait_for(lambda: live.number != seen, timeout=0.5):
                        continue
                    seen, frame = live.number, live.frame
                encoder.stdin.write(frame)
        except (BrokenPipeError, ValueError):
            pass

    def log_message(self, *args):
        pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--scale", type=float, default=2 / 3)
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--crf", type=int, default=23, help="nhỏ hơn thì nét hơn")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    width, height = (2 * round(v * args.scale / 2) for v in (lilies.WIDTH, lilies.HEIGHT))
    pool = ProcessPoolExecutor(args.workers, multiprocessing.get_context("fork"),
                               init_worker, (width, height))
    pool.submit(render, 0.0).result()  # fork đủ tiến trình trước khi tạo luồng
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.daemon_threads = True
    server.video = (width, height, args.fps, args.crf)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"http://{args.host}:{args.port}/", flush=True)
    live.run(pool, args.fps, args.workers * 2)


if __name__ == "__main__":
    main()
