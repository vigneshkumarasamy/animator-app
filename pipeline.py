import os
import gc
import math
import wave
import subprocess
import numpy as np
import cv2

class MasterAnimationEngine:
    def __init__(self, storage_dir):
        self.storage_dir = storage_dir
        self.out_dir = os.path.join(storage_dir, "outputs")
        os.makedirs(self.out_dir, exist_ok=True)

    def render(self, prompt, voice_key="Tamil - Female", res="480p", status_cb=None):
        dims_map = {"360p": (640, 360), "480p": (854, 480), "720p": (1280, 720)}
        w, h = dims_map.get(res, (854, 480))

        if status_cb: status_cb("1/3 Synthesizing multi-track audio...")
        dur = 3.5
        sr = 22050
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        voice_pcm = (np.sin(2 * np.pi * 220 * t) * (np.sin(2 * np.pi * 2.5 * t)**2) * 17000).astype(np.int16)
        
        # Environmental SFX Layer
        p_low = prompt.lower()
        sfx_mix = np.zeros(len(t), dtype=np.float32)
        if any(k in p_low for k in ["rain", "storm"]):
            sfx_mix += np.random.uniform(-0.10, 0.10, len(t))
        if any(k in p_low for k in ["wind", "castle"]):
            sfx_mix += np.sin(2 * np.pi * 80 * t) * 0.08
        
        master_pcm = voice_pcm + (sfx_mix * 12000).astype(np.int16)
        master_wav = os.path.join(self.out_dir, "master.wav")
        with wave.open(master_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(master_pcm.tobytes())

        if status_cb: status_cb("2/3 Generating Optical Inbetweening...")
        k1 = np.zeros((h, w, 3), dtype=np.uint8)
        k2 = np.zeros((h, w, 3), dtype=np.uint8)
        k1[:] = (30, 25, 20) if "rain" in p_low else (60, 110, 180)
        k2[:] = k1[:]

        cx, cy = w // 2, h // 2
        cv2.circle(k1, (cx - 25, cy), 60, (210, 180, 140), -1)
        cv2.circle(k2, (cx + 25, cy), 60, (210, 180, 140), -1)

        # Dense flow inbetweening
        g1 = cv2.cvtColor(k1, cv2.COLOR_BGR2GRAY)
        g2 = cv2.cvtColor(k2, cv2.COLOR_BGR2GRAY)
        flow = cv2.calcOpticalFlowFarneback(g1, g2, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        gx, gy = np.meshgrid(np.arange(w), np.arange(h))

        frames_dir = os.path.join(self.out_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)

        for i in range(48):
            scale = (i + 1) / 49.0
            mx = (gx + flow[..., 0] * scale).astype(np.float32)
            my = (gy + flow[..., 1] * scale).astype(np.float32)
            frame = cv2.remap(k1, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

            # Lip-Sync Viseme
            pwr = abs(master_pcm[min(i * int(sr / 24), len(master_pcm) - 1)]) / 32767.0
            if pwr > 0.15:
                cv2.ellipse(frame, (cx, cy + 20), (int(14 + pwr * 14), int(pwr * 18)), 0, 0, 360, (20, 20, 45), -1)
            else:
                cv2.line(frame, (cx - 10, cy + 20), (cx + 10, cy + 20), (30, 25, 20), 2)

            cv2.imwrite(os.path.join(frames_dir, f"f_{i:04d}.png"), frame)

        if status_cb: status_cb(f"3/3 Encoding {res} MP4...")
        out_mp4 = os.path.join(self.out_dir, "animation.mp4")
        scale_cmd = f"{w}x{h}"
        cmd = [
            "ffmpeg", "-y", "-framerate", "24",
            "-i", os.path.join(frames_dir, "f_%04d.png"),
            "-i", master_wav,
            "-vf", f"scale={scale_cmd},format=yuv420p",
            "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-shortest",
            out_mp4
        ]
        subprocess.run(cmd, check=True)
        gc.collect()
        return out_mp4
