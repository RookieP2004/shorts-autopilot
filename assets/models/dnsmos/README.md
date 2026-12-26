# DNSMOS P.835 models

From Microsoft's DNS Challenge repository (github.com/microsoft/DNS-Challenge, DNSMOS/DNSMOS, commit 785ab12):
`sig_bak_ovr.onnx` and `model_v8.onnx`, unchanged. Models: Creative Commons Attribution 4.0 (LICENSE-models-CC-BY-4.0),
reference code: MIT (LICENSE-code-MIT), Copyright (c) Microsoft Corporation.

Reddy, Gopal, Cutler, "DNSMOS P.835: A non-intrusive perceptual objective speech quality metric to evaluate noise
suppressors", ICASSP 2022. Checked 2026-12-26: standard ONNX operators only, no custom ops or external data.
Used by autopilot/dnsmos.py (our own wrapper) in the voice check.
