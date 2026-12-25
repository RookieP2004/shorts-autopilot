#!/usr/bin/env bash
# Optional second voice engine for the pace map: Chatterbox (MIT, github.com/resemble-ai/chatterbox), in its own
# Python 3.11 environment at /root/cbx so its pinned packages never touch the renderer's. About 3 minutes the first time
# (CPU PyTorch from download.pytorch.org, then PyPI), plus ~1 GB of model weights from Hugging Face on first use.
# Only needed when style.json voice.engine is "chatterbox"; the default engine (Kokoro + pace map) needs none of this.
set -euo pipefail
ENV=${CBX_ENV:-/root/cbx}
[ -x "$ENV/bin/python" ] && "$ENV/bin/python" -c "import chatterbox" 2>/dev/null && { echo "chatterbox ready"; exit 0; }
uv venv -q -p /usr/bin/python3.11 "$ENV"
mkdir -p /tmp/cbx-wheels && cd /tmp/cbx-wheels
for f in torch-2.6.0%2Bcpu-cp311-cp311-linux_x86_64.whl torchaudio-2.6.0%2Bcpu-cp311-cp311-linux_x86_64.whl; do
  out=$(python3 -c "import urllib.parse,sys;print(urllib.parse.unquote(sys.argv[1]))" "$f")
  [ -s "$out" ] || curl -fsSL --retry 3 -o "$out" "https://download.pytorch.org/whl/cpu/$f"
done
VIRTUAL_ENV="$ENV" uv pip install -q ./torch-2.6.0+cpu-cp311-cp311-linux_x86_64.whl ./torchaudio-2.6.0+cpu-cp311-cp311-linux_x86_64.whl
VIRTUAL_ENV="$ENV" uv pip install -q chatterbox-tts "setuptools<81"
"$ENV/bin/python" -c "import chatterbox; print('chatterbox ready')"
