import re
import logging
import torch
import torchaudio

WEB_DIRECTORY = "./js"


class AudioConcatMulti:
    """
    Concatenate any number of ComfyUI AUDIO inputs in numeric order.

    The frontend JS keeps one empty AUDIO socket at the bottom and adds
    another one whenever the last socket is connected.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "audio_1": ("AUDIO",),
            }
        }

    RETURN_TYPES = ("AUDIO",)
    RETURN_NAMES = ("audio",)
    FUNCTION = "concat_audio"
    CATEGORY = "audio"
    DESCRIPTION = (
        "Concatenates a variable number of AUDIO inputs in order. "
        "Mono inputs are duplicated to stereo. Different sample rates "
        "are resampled once to the highest connected sample rate."
    )

    @staticmethod
    def _collect_audio_inputs(kwargs):
        numbered = []
        for key, value in kwargs.items():
            match = re.fullmatch(r"audio_(\d+)", key)
            if match and value is not None:
                numbered.append((int(match.group(1)), value))
        numbered.sort(key=lambda item: item[0])
        return [value for _, value in numbered]

    @staticmethod
    def _to_stereo_if_mono(waveform, label):
        if waveform.ndim != 3:
            raise ValueError(
                f"AudioConcatMulti: {label} waveform must have shape "
                f"[batch, channels, samples], got {tuple(waveform.shape)}."
            )
        if waveform.shape[1] == 1:
            logging.info(
                "AudioConcatMulti: Converted %s from mono to stereo.", label
            )
            waveform = waveform.repeat(1, 2, 1)
        return waveform

    def concat_audio(self, **kwargs):
        audios = self._collect_audio_inputs(kwargs)

        if not audios:
            return (None,)

        if len(audios) == 1:
            return (audios[0],)

        sample_rates = []
        prepared = []

        for i, audio in enumerate(audios, start=1):
            if not isinstance(audio, dict) or "waveform" not in audio or "sample_rate" not in audio:
                raise ValueError(
                    f"AudioConcatMulti: audio_{i} is not a valid ComfyUI AUDIO object."
                )

            waveform = self._to_stereo_if_mono(audio["waveform"], f"audio_{i}")
            sample_rate = int(audio["sample_rate"])

            prepared.append(waveform)
            sample_rates.append(sample_rate)

        target_rate = max(sample_rates)

        resampled = []
        for i, (waveform, source_rate) in enumerate(zip(prepared, sample_rates), start=1):
            if source_rate != target_rate:
                logging.info(
                    "AudioConcatMulti: Resampling audio_%d from %dHz to %dHz.",
                    i, source_rate, target_rate
                )
                waveform = torchaudio.functional.resample(
                    waveform, source_rate, target_rate
                )
            resampled.append(waveform)

        batch_sizes = {waveform.shape[0] for waveform in resampled}
        if len(batch_sizes) != 1:
            raise ValueError(
                "AudioConcatMulti: all connected AUDIO inputs must have the same batch size. "
                f"Got batch sizes: {sorted(batch_sizes)}"
            )

        channel_counts = {waveform.shape[1] for waveform in resampled}
        if len(channel_counts) != 1:
            raise ValueError(
                "AudioConcatMulti: channel counts do not match after mono-to-stereo conversion. "
                f"Got channel counts: {sorted(channel_counts)}"
            )

        concatenated = torch.cat(resampled, dim=2)

        return ({
            "waveform": concatenated,
            "sample_rate": target_rate,
        },)


NODE_CLASS_MAPPINGS = {
    "AudioConcatMulti": AudioConcatMulti,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "AudioConcatMulti": "Audio Concat Multi",
}
