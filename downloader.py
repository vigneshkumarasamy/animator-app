import os
import urllib.request

MODELS = {
    "qwen_0_5b": {
        "url": "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf",
        "file": "qwen2.5-0.5b-instruct-q4_k_m.gguf"
    },
    "tts_ta_female": {
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/ta/ta_IN/jaya/medium/ta_IN-jaya-medium.onnx",
        "file": "ta_female.onnx"
    },
    "tts_ta_male": {
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/ta/ta_IN/kani/medium/ta_IN-kani-medium.onnx",
        "file": "ta_male.onnx"
    },
    "tts_en_female": {
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/hfc_female/medium/en_US-hfc_female-medium.onnx",
        "file": "en_female.onnx"
    },
    "tts_en_male": {
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
        "file": "en_male.onnx"
    }
}

def get_app_storage_dir():
    try:
        from android.storage import app_storage_path
        base = app_storage_path()
    except Exception:
        base = os.path.expanduser("~")
    target = os.path.join(base, "models")
    os.makedirs(target, exist_ok=True)
    return target

def download_file(url, dest_path, progress_cb=None):
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 1024:
        return True
    def _hook(count, block_size, total_size):
        if progress_cb and total_size > 0:
            percent = int(count * block_size * 100 / total_size)
            progress_cb(min(percent, 100))
    try:
        urllib.request.urlretrieve(url, dest_path, reporthook=_hook)
        return True
    except Exception as e:
        print("Download error:", e)
        return False
