# -*- coding: utf-8 -*-
"""Gera as capas dos artigos novos com o Krea 2 Turbo no ComfyUI local (127.0.0.1:8188).

Uso: python fonte/capas.py   (pula as capas que já existem em globo/blog/img/)
"""
import json
import random
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from artigos_novos import ARTIGOS  # noqa: E402

SERVIDOR = "http://127.0.0.1:8188"
DESTINO = Path(__file__).resolve().parent.parent / "globo" / "blog" / "img"
SAIDA_COMFY = Path("E:/ComfyUI/ComfyUI_windows_portable/ComfyUI/output")
FINAL = ", photorealistic, natural colors, high detail. Absolutely no text, no letters, no words, no logos, no watermark."


def grafo(prompt, semente):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "krea2_turbo_int8_convrot.safetensors", "weight_dtype": "default"}, "_meta": {"title": "Modelo Krea 2 Turbo"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_4b_fp8_scaled.safetensors", "type": "krea2", "device": "default"}, "_meta": {"title": "Codificador de texto"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}, "_meta": {"title": "VAE"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt + FINAL}, "_meta": {"title": "Prompt"}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}, "_meta": {"title": "Negativo vazio"}},
        "6": {"class_type": "EmptyLatentImage", "inputs": {"width": 1216, "height": 832, "batch_size": 1}, "_meta": {"title": "Tamanho"}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0],
                                                    "seed": semente, "steps": 8, "cfg": 1, "sampler_name": "euler", "scheduler": "simple", "denoise": 1}, "_meta": {"title": "Amostragem"}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}, "_meta": {"title": "Decodificar"}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "hub_capa"}, "_meta": {"title": "Salvar"}},
    }


def pedir(caminho, dados=None):
    req = urllib.request.Request(SERVIDOR + caminho, data=json.dumps(dados).encode() if dados else None,
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


for a in ARTIGOS:
    alvo = DESTINO / f"{a['capa']}.webp"
    if alvo.exists():
        continue
    pid = pedir("/prompt", {"prompt": grafo(a["prompt"], random.randint(1, 2**40))})["prompt_id"]
    print("gerando", a["capa"], pid, flush=True)
    while True:
        time.sleep(4)
        h = pedir(f"/history/{pid}")
        if pid in h:
            break
    saidas = h[pid]["outputs"]["9"]["images"]
    arq = SAIDA_COMFY / saidas[0].get("subfolder", "") / saidas[0]["filename"]
    Image.open(arq).convert("RGB").save(alvo, quality=84)
    print("ok", alvo.name, flush=True)
