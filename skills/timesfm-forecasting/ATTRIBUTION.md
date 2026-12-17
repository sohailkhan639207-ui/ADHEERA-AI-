# TimesFM skill attribution

This directory vendors the forecasting agent skill and its supporting scripts/reference docs from:

- Upstream: https://github.com/google-research/timesfm
- Skill source: https://github.com/google-research/timesfm/tree/master/timesfm-forecasting
- Upstream revision: master (retrieved 2026-12-17)
- Source code license: Apache License 2.0 (see upstream LICENSE).

The upstream repository states that TimesFM 3.0 pretrained weights have a separate non-commercial license. This skill is configured as research/documentation only; it does not download model weights or connect to a broker.

On Android/Termux, run the preflight checker first. PyTorch/TimesFM installation may not be supported by the device's Python/ARM environment; do not attempt a large dependency install unless the preflight and package compatibility checks pass.
