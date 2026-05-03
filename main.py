from fastapi import FastAPI
import yt_dlp
import os
from fastapi.responses import FileResponse

app = FastAPI()

DOWNLOAD_PATH = "downloads"
os.makedirs(DOWNLOAD_PATH, exist_ok=True)

@app.get("/")
def home():
    return {"status": "ok"}

@app.get("/search")
def search(q: str):
    with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True}) as ydl:
        res = ydl.extract_info(f"ytsearch5:{q}", download=False)

    return [
        {
            "title": v['title'],
            "url": f"https://www.youtube.com/watch?v={v['id']}",
            "thumbnail": f"https://img.youtube.com/vi/{v['id']}/0.jpg"
        }
        for v in res['entries']
    ]

@app.post("/download")
def download(url: str):

    ydl_opts = {
        'outtmpl': f'{DOWNLOAD_PATH}/%(title)s.%(ext)s',
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
        }]
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)

    filename = ydl.prepare_filename(info)
    mp3 = os.path.splitext(filename)[0] + ".mp3"

    return {
        "title": info["title"],
        "file_url": f"/file/{os.path.basename(mp3)}"
    }

@app.get("/file/{name}")
def get_file(name: str):
    return FileResponse(os.path.join(DOWNLOAD_PATH, name))