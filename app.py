import os, time, uuid, glob
from flask import Flask, request, jsonify, send_from_directory
import yt_dlp

BASE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
OUT = os.path.join(os.path.dirname(__file__), "downloads")
os.makedirs(OUT, exist_ok=True)

def cleanup(max_age=1800):
    now = time.time()
    for f in glob.glob(os.path.join(OUT, "*")):
        if now - os.path.getmtime(f) > max_age:
            try: os.remove(f)
            except OSError: pass

@app.get("/")
def index():
    return send_from_directory(BASE, "index.html")

@app.post("/api/download")
def download():
    cleanup()
    d = request.get_json(silent=True) or {}
    url = (d.get("url") or "").strip()
    fmt = d.get("format", "mp4")
    q = d.get("quality", "")
    if not url.startswith(("http://", "https://")):
        return jsonify(error="bad url"), 400

    uid = uuid.uuid4().hex[:10]
    opts = {"outtmpl": os.path.join(OUT, uid + ".%(ext)s"),
            "noplaylist": True, "quiet": True, "max_filesize": 500 * 1024 * 1024}
    if fmt == "mp3":
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                   "preferredcodec": "mp3", "preferredquality": "192"}]
    else:
        h = q.replace("p", "") if q.endswith("p") else None
        sel = f"[height<={h}]" if h and h.isdigit() else ""
        opts["format"] = f"bv*{sel}+ba/b{sel}/b"
        opts["merge_output_format"] = "mp4"

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
    except Exception:
        return jsonify(error="failed"), 422

    files = glob.glob(os.path.join(OUT, uid + ".*"))
    if not files:
        return jsonify(error="not found"), 500
    return jsonify(download_url="/files/" + os.path.basename(files[0]))

@app.get("/files/<name>")
def files(name):
    return send_from_directory(OUT, name, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
