import argparse
import asyncio
import base64
import math
import os
import random
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent.resolve()
HTML_FILE = ROOT / "index.html"
DURATION = 30.0

SCENES = [
    {
        "id": 1,
        "start": 0.12,
        "max_dur": 4.78,
        "rate": "+16%",
        "text": "বিলের তারিখটা আবার ভুলে গেছেন? এত কিছু মনে রাখবেন কীভাবে?",
    },
    {
        "id": 2,
        "start": 5.12,
        "max_dur": 4.78,
        "rate": "+18%",
        "text": "এবার সব এক জায়গায়! আপনার হোয়াটসঅ্যাপে, স্মৃতি লাইফের সাথে।",
    },
    {
        "id": 3,
        "start": 10.12,
        "max_dur": 6.76,
        "rate": "+18%",
        "text": "একবার বলে দিন, একবারের জন্য কিংবা প্রতিদিন, প্রতি সপ্তাহে, প্রতি মাসে। মনে করিয়ে দেবে ঠিক সময়ে।",
    },
    {
        "id": 4,
        "start": 17.12,
        "max_dur": 5.76,
        "rate": "+12%",
        "text": "দরকারি ফাইলও রাখুন এক জায়গায়। প্রয়োজন হলে মেসেজ করেই ফিরে পাবেন।",
    },
    {
        "id": 5,
        "start": 23.12,
        "max_dur": 6.72,
        "rate": "+24%",
        "text": "লিখে বলুন, কিংবা ভয়েস মেসেজে। চারটা অ্যাপের কাজ, এক চ্যাটে। চ্যাট উইথ স্মৃতি লাইফ টুডে!",
    },
]


def get_audio_duration(ffmpeg_exe: str, audio_path: Path) -> float:
    res = subprocess.run(
        [ffmpeg_exe, "-i", str(audio_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


async def synthesize_vo_clips(tmp: Path, voice: str, ffmpeg_exe: str):
    clips = []
    for sc in SCENES:
        raw_mp3 = tmp / f"vo_raw_{sc['id']}.mp3"
        fit_wav = tmp / f"vo_fit_{sc['id']}.wav"
        print(f"Generating VO Scene 0{sc['id']} ({voice})...")
        last_err = None
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(sc["text"], voice, rate=sc["rate"], pitch="+0Hz")
                await comm.save(str(raw_mp3))
                last_err = None
                break
            except Exception as exc:
                last_err = exc
                await asyncio.sleep(1.2 * (attempt + 1))
        if last_err is not None:
            raise last_err

        trim_wav = tmp / f"vo_trim_{sc['id']}.wav"
        # Trim ONLY leading and trailing silence — never mid-sentence pauses!
        trim_filter = (
            "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,"
            "areverse,"
            "silenceremove=start_periods=1:start_silence=0.06:start_threshold=-45dB,"
            "areverse"
        )
        subprocess.run(
            [
                ffmpeg_exe, "-y", "-i", str(raw_mp3),
                "-af", trim_filter,
                "-ar", "44100", "-ac", "2", str(trim_wav),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        dur = get_audio_duration(ffmpeg_exe, trim_wav)
        if dur > sc["max_dur"] and sc["max_dur"] > 0.5:
            speed = min(1.30, (dur / sc["max_dur"]) * 1.02)
            subprocess.run(
                [
                    ffmpeg_exe, "-y", "-i", str(trim_wav),
                    "-af", f"atempo={speed:.3f}",
                    "-ar", "44100", "-ac", "2", str(fit_wav),
                ],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        else:
            fit_wav = trim_wav
        final_dur = get_audio_duration(ffmpeg_exe, fit_wav)
        print(f"  Scene 0{sc['id']}: trimmed={dur:.2f}s -> fit={final_dur:.2f}s (slot {sc['max_dur']:.2f}s)")
        clips.append((sc["start"], fit_wav))
    return clips


def generate_bgm_sfx_wav(out_path: Path):
    sr = 44100
    n_samples = int(DURATION * sr)
    buf_l = [0.0] * n_samples
    buf_r = [0.0] * n_samples

    def add_tone(start_s, dur_s, freq, amp=0.1, kind="triangle", pan=0.0, decay=4.5, pitch_end=None):
        s0 = max(0, int(start_s * sr))
        s1 = min(n_samples, int((start_s + dur_s) * sr))
        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        phase = 0.0
        for i in range(s0, s1):
            t = (i - s0) / sr
            p = t / max(dur_s, 1e-6)
            f = freq if pitch_end is None else freq * ((pitch_end / freq) ** min(1.0, p))
            phase += (2.0 * math.pi * f) / sr
            if kind == "sine":
                val = math.sin(phase)
            elif kind == "triangle":
                val = (2.0 / math.pi) * math.asin(math.sin(phase))
            elif kind == "soft_saw":
                val = math.sin(phase) + 0.35 * math.sin(2 * phase) + 0.12 * math.sin(3 * phase)
            else:
                val = math.sin(phase)
            env = min(1.0, t / 0.008) * math.exp(-decay * p)
            sample = val * env * amp
            buf_l[i] += sample * gl
            buf_r[i] += sample * gr

    def add_shaker(start_s, dur_s=0.05, amp=0.025, pan=0.25):
        rng = random.Random(int(start_s * 1000))
        s0 = max(0, int(start_s * sr))
        s1 = min(n_samples, int((start_s + dur_s) * sr))
        prev = 0.0
        for i in range(s0, s1):
            t = (i - s0) / sr
            p = t / max(dur_s, 1e-6)
            w = rng.uniform(-1.0, 1.0)
            hp = w - 0.82 * prev
            prev = w
            env = math.exp(-7.0 * p)
            sample = hp * env * amp
            buf_l[i] += sample * (1.0 - max(0, pan) * 0.5)
            buf_r[i] += sample * (1.0 + min(0, pan) * 0.5)

    bpm = 116.0
    beat = 60.0 / bpm
    chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 392.00],  # G6
    ]

    total_beats = int(DURATION / beat)
    for b in range(total_beats):
        bt = b * beat
        if bt >= 29.0:
            break
        chord = chords[(b // 4) % len(chords)]

        # Warm soft pad chord every bar
        if b % 4 == 0:
            for ci, f in enumerate(chord):
                add_tone(bt, beat * 3.9, f * 0.5, amp=0.042, kind="sine", pan=(ci - 1.5) * 0.35, decay=1.4)

        # Gentle kick on beats 0 & 2
        if b % 2 == 0 and bt < 28.4:
            add_tone(bt, 0.16, 130.0, amp=0.22, kind="sine", decay=6.0, pitch_end=44.0)

        # Crisp shaker offbeat
        if bt + beat * 0.5 < 28.8:
            add_shaker(bt + beat * 0.5, 0.045, amp=0.022, pan=0.28 if b % 2 == 0 else -0.28)

        # Light upbeat marimba-like pluck arpeggio
        note = chord[b % len(chord)]
        add_tone(bt, beat * 0.78, note, amp=0.088, kind="triangle", pan=-0.22 if b % 2 == 0 else 0.22, decay=3.6)
        if b % 2 == 1 and bt + beat * 0.5 < 28.6:
            spark = chord[(b + 2) % len(chord)] * 2.0
            add_tone(bt + beat * 0.5, beat * 0.55, spark, amp=0.036, kind="sine", pan=0.35, decay=4.5)

    # Synced SFX matching exact canvas animation cues
    # Scene 01 bill overdue thud
    add_tone(2.50, 0.28, 196.0, amp=0.22, kind="soft_saw", decay=5.0, pitch_end=128.0)
    add_tone(2.60, 0.32, 146.8, amp=0.18, kind="triangle", decay=4.5, pitch_end=98.0)
    # Scene 02 app-merge ascending pops
    for idx, freq in enumerate([523.25, 659.25, 783.99, 1046.50]):
        add_tone(5.80 + idx * 0.25, 0.18, freq, amp=0.12, kind="sine", decay=5.5, pan=(idx - 1.5) * 0.3)
    # Scene 02 logo sparkle chord
    for freq in [523.25, 659.25, 783.99, 1046.50]:
        add_tone(7.70, 0.9, freq, amp=0.075, kind="sine", decay=2.8)
    # Scene 03 notification ding
    add_tone(14.95, 0.20, 880.0, amp=0.16, kind="sine", decay=5.0)
    add_tone(15.08, 0.45, 1318.5, amp=0.14, kind="sine", decay=3.6)
    # Scene 04 recall chime
    add_tone(21.20, 0.20, 659.25, amp=0.13, kind="sine", decay=5.0)
    add_tone(21.32, 0.40, 987.77, amp=0.13, kind="sine", decay=3.8)
    # Scene 05 final warm brand chord flourish
    for ci, freq in enumerate([261.63, 392.00, 523.25, 659.25, 783.99]):
        add_tone(25.90 + ci * 0.05, 3.6, freq, amp=0.085, kind="triangle" if ci < 2 else "sine", decay=1.8, pan=(ci - 2) * 0.25)

    # Gentle fade-out last 0.8s + soft tanh limiter
    fade_start = int((DURATION - 0.8) * sr)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray(n_samples * 4)
        for i in range(n_samples):
            fade = 1.0 if i < fade_start else max(0.0, (n_samples - i) / (n_samples - fade_start))
            l = math.tanh(buf_l[i] * fade) * 0.92
            r = math.tanh(buf_r[i] * fade) * 0.92
            struct.pack_into("<hh", frames, i * 4, int(l * 32767), int(r * 32767))
        wf.writeframes(frames)


def mix_audio(ffmpeg_exe: str, bgm_wav: Path, vo_clips, out_wav: Path):
    cmd = [ffmpeg_exe, "-y", "-i", str(bgm_wav)]
    filter_parts = ["[0:a]volume=0.30[bgm]"]
    labels = ["[bgm]"]
    for idx, (start_s, clip_path) in enumerate(vo_clips, start=1):
        cmd.extend(["-i", str(clip_path)])
        delay_ms = int(start_s * 1000)
        filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume=1.35[v{idx}]")
        labels.append(f"[v{idx}]")

    mix_in = "".join(labels)
    filter_parts.append(f"{mix_in}amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[out]")
    cmd.extend([
        "-filter_complex", ";".join(filter_parts),
        "-map", "[out]",
        "-t", f"{DURATION:.2f}",
        "-ar", "44100", "-ac", "2",
        str(out_wav),
    ])
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def render_mp4(ffmpeg_exe: str, audio_wav: Path, out_mp4: Path, ratio: str, site: str, fps: int):
    w, h = (720, 1280) if ratio == "9:16" else (1280, 720)
    total_frames = int(DURATION * fps)
    url = HTML_FILE.as_uri() + f"?capture=1&ratio={ratio}&site={site}&t=0"

    ff_cmd = [
        ffmpeg_exe, "-y",
        "-f", "image2pipe",
        "-vcodec", "mjpeg",
        "-framerate", str(fps),
        "-i", "-",
        "-i", str(audio_wav),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(out_mp4),
    ]

    print(f"Rendering {ratio} ({w}x{h}) @ {fps}fps -> {out_mp4.name} ({total_frames} frames)...")
    ff_proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": w, "height": h})
        page.goto(url, wait_until="networkidle", timeout=30000)
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(300)

        for i in range(total_frames):
            t = (i / fps)
            data_url = page.evaluate(
                "(t) => { window.__smriti.render(t); return document.getElementById('stage').toDataURL('image/jpeg', 0.94); }",
                t,
            )
            b64 = data_url.split(",", 1)[1]
            ff_proc.stdin.write(base64.b64decode(b64))
            if (i + 1) % 150 == 0 or i + 1 == total_frames:
                print(f"  Frame {i + 1}/{total_frames} ({(i + 1) / total_frames * 100:.0f}%)")

        browser.close()

    ff_proc.stdin.close()
    err = ff_proc.stderr.read().decode("utf-8", errors="ignore")
    ret = ff_proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed ({ret}):\n{err[-1200:]}")
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"Done: {out_mp4} ({size_mb:.2f} MB)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--voice", default="bn-IN-BashkarNeural", help="edge-tts voice name")
    parser.add_argument("--ratio", default="both", choices=["16:9", "9:16", "both"])
    parser.add_argument("--site", default="www.smritilife.com")
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        vo_clips = asyncio.run(synthesize_vo_clips(tmp, args.voice, ffmpeg_exe))
        bgm_wav = tmp / "bgm.wav"
        print("Synthesizing 116 BPM upbeat electronic BGM + SFX...")
        generate_bgm_sfx_wav(bgm_wav)
        master_wav = tmp / "master.wav"
        print("Mixing Bangladeshi Bengali VO + ducked BGM + SFX...")
        mix_audio(ffmpeg_exe, bgm_wav, vo_clips, master_wav)

        ratios = ["16:9", "9:16"] if args.ratio == "both" else [args.ratio]
        for r in ratios:
            suffix = "16x9-youtube" if r == "16:9" else "9x16-reels"
            out_mp4 = ROOT / f"smritiLife-30s-{suffix}.mp4"
            render_mp4(ffmpeg_exe, master_wav, out_mp4, r, args.site, args.fps)


if __name__ == "__main__":
    main()
