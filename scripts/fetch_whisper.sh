#!/usr/bin/env bash
# Put the faster-whisper models (base.en for word times, small.en for the voice check) into the Hugging Face cache by
# direct file downloads, so the voice check works even when the Hub API rate-limits this IP (lesson 2026-12-29).
# Then run renders with HF_HUB_OFFLINE=1 so nothing asks the API again.
set -u
for m in base.en small.en; do
  R=Systran/faster-whisper-$m
  D=~/.cache/huggingface/hub/models--Systran--faster-whisper-$m
  mkdir -p "$D/refs" "$D/snapshots/local"
  [ -s "$D/refs/main" ] || echo -n local > "$D/refs/main"
  S="$D/snapshots/$(cat "$D/refs/main")"
  mkdir -p "$S"
  for f in config.json vocabulary.txt tokenizer.json model.bin; do
    for try in 1 2 3 4 5 6; do
      [ -s "$S/$f" ] && break
      curl -sSfL -o "$S/$f.part" "https://huggingface.co/$R/resolve/main/$f" && mv "$S/$f.part" "$S/$f" && break
      echo "retry $f in 60 s"; sleep 60
    done
  done
done
HF_HUB_OFFLINE=1 python3 -c "from faster_whisper import WhisperModel; WhisperModel('small.en', device='cpu', compute_type='int8'); print('whisper ok')"
