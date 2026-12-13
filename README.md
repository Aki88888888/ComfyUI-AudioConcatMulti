# Audio Concat Multi for ComfyUI

Experimental custom node that behaves like an auto-expanding "Make Image Batch",
but for ComfyUI `AUDIO`.

<img width="519" height="322" alt="image" src="https://github.com/user-attachments/assets/59a95b60-0790-41ce-b7fc-2b57ad7c7391" />

## What it does

- Starts with `audio_1`.
- Connect `audio_1` -> `audio_2` appears.
- Connect `audio_2` -> `audio_3` appears.
- Continues as needed.
- Concatenates connected inputs in numeric order.
- Keeps one empty input socket at the bottom.
- Converts mono inputs to stereo.
- If sample rates differ, resamples each input once to the highest connected rate.

This is intended for workflows such as:

`H3 clip 1 VAEDecodeAudio`
`H3 clip 2 VAEDecodeAudio`
`H3 clip 3 VAEDecodeAudio`
`...`
-> `Audio Concat Multi`
-> `CreateVideo`

## Install

1. Extract the folder `ComfyUI-AudioConcatMulti` into:

   `ComfyUI/custom_nodes/`

   Final path should look like:

   `ComfyUI/custom_nodes/ComfyUI-AudioConcatMulti/__init__.py`

2. Fully restart ComfyUI.

3. Hard-refresh the browser once (`Ctrl + Shift + R`).

4. Search for:

   `Audio Concat Multi`

   Category: `audio`

## Notes

- This does **not** modify ComfyUI's built-in `AudioConcat`.
- Inputs are concatenated as `audio_1 -> audio_2 -> audio_3 -> ...`.
- H3 normally outputs stereo audio, so the mono conversion is mostly a compatibility safeguard.
- All inputs must have the same batch size.
- If a connected multi-channel input has a channel count other than the other inputs,
  the node stops with a clear error instead of silently changing channels.
- This is an experimental node. Keep the original H3 workflow until the test is stable.

## Uninstall

Delete:

`ComfyUI/custom_nodes/ComfyUI-AudioConcatMulti`

and restart ComfyUI.
