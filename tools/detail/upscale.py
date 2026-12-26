"""Real-ESRGAN x4 (anime, 6 blocks): BSD-3 network of xinntao, used only to enlarge existing sprites."""
import hashlib
import os
import pathlib
import urllib.request

import torch
import torch.nn.functional as F
from safetensors.torch import load
from torch import nn

URL = "https://huggingface.co/hlky/RealESRGAN_x4plus_anime_6B/resolve/main/diffusion_pytorch_model.safetensors"
SHA256 = "443f8a2e8901b129924b1164a8d7cc6986b098012afe45ea310a7cb9e1a4a143"
CACHE = pathlib.Path(os.environ.get("XDG_CACHE_HOME", pathlib.Path.home() / ".cache")) / "mugen-assets" / "anime6b.safetensors"


def weights():
    if not CACHE.exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL, timeout=120) as reply:
            CACHE.write_bytes(reply.read())
    data = CACHE.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        CACHE.unlink()
        raise SystemExit("the downloaded network does not match its checksum")
    return load(data)


def leaky(x):
    return F.leaky_relu(x, 0.2)


def conv(inputs, outputs):
    return nn.Conv2d(inputs, outputs, 3, 1, 1)


class Dense(nn.Module):
    def __init__(self):
        super().__init__()
        for i in range(5):
            setattr(self, f"conv{i + 1}", conv(64 + 32 * i, 32 if i < 4 else 64))

    def forward(self, x):
        seen = [x]
        for i in range(1, 5):
            seen.append(leaky(getattr(self, f"conv{i}")(torch.cat(seen, 1))))
        return self.conv5(torch.cat(seen, 1)) * 0.2 + x


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.rdb1, self.rdb2, self.rdb3 = Dense(), Dense(), Dense()

    def forward(self, x):
        return self.rdb3(self.rdb2(self.rdb1(x))) * 0.2 + x


class Upscaler(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv_first, self.conv_last = conv(3, 64), conv(64, 3)
        self.body = nn.Sequential(*[Block() for _ in range(6)])
        for name in ("conv_body", "conv_up1", "conv_up2", "conv_hr"):
            setattr(self, name, conv(64, 64))
        self.load_state_dict(weights())
        self.eval()

    def forward(self, x):
        flat = self.conv_first(x)
        flat = flat + self.conv_body(self.body(flat))
        for step in (self.conv_up1, self.conv_up2):
            flat = leaky(step(F.interpolate(flat, scale_factor=2)))
        return self.conv_last(leaky(self.conv_hr(flat)))

    @torch.no_grad()
    def enlarge(self, rgb):
        batch = torch.from_numpy(rgb / 255.0).float().permute(2, 0, 1)[None]
        return self(batch)[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255
