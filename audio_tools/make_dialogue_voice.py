"""Generate multi-voice dialogue audio (narrator + character voices) via edge-tts + ffmpeg.

Each beat in plan.json can optionally have `"speaker": "<role>"` (default: "narrator").
Outputs `bounce/clips/<name>/audio/vo_raw.mp3` so `make_video.py voice` aligns it into timings.json.
"""
import asyncio
import json
import os
import subprocess
import sys
import tempfile

import edge_tts

VOICES = {
    "narrator": "en-US-AndrewNeural",
    "leo": "en-US-BrianNeural",
    "theo": "en-US-BrianNeural",
    "ben": "en-US-BrianNeural",
    "jax": "en-US-ChristopherNeural",
    "mia": "en-US-AriaNeural",
    "lily": "en-US-JennyNeural",
    "nora": "en-US-JennyNeural",
    "mom": "en-US-EmmaNeural",
    "dad": "en-US-GuyNeural",
    "principal": "en-US-GuyNeural",
    "mayor": "en-US-EricNeural",
    "gary": "en-US-EricNeural",
    "teacher": "en-US-EmmaNeural",
}


async def _synth_all(beats, tmpdir):
    files = []
    for i, b in enumerate(beats):
        speaker = b.get("speaker", "narrator")
        voice = VOICES.get(speaker, VOICES["narrator"])
        out_mp3 = os.path.join(tmpdir, f"b_{i:03d}.mp3")
        comm = edge_tts.Communicate(b["text"], voice, rate="+8%")
        await comm.save(out_mp3)
        files.append(out_mp3)
    return files


def build_dialogue_vo(clip_dir):
    plan = json.load(open(os.path.join(clip_dir, "plan.json"), encoding="utf8"))
    beats = plan["beats"]
    out_dir = os.path.join(clip_dir, "audio")
    os.makedirs(out_dir, exist_ok=True)
    out_mp3 = os.path.join(out_dir, "vo_raw.mp3")

    with tempfile.TemporaryDirectory() as tmpdir:
        files = asyncio.run(_synth_all(beats, tmpdir))
        list_txt = os.path.join(tmpdir, "list.txt")
        with open(list_txt, "w", encoding="utf8") as f:
            for p in files:
                f.write(f"file '{p}'\n")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_txt, "-c:a", "libmp3lame", "-q:a", "2", out_mp3],
            check=True,
            capture_output=True,
        )
    print("dialogue voice ->", out_mp3)


if __name__ == "__main__":
    build_dialogue_vo(os.path.abspath(sys.argv[1]))
