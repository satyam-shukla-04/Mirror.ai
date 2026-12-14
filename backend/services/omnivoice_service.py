import os
from pathlib import Path

class OmniVoiceService:

    _model = None

    @classmethod
    def get_model(cls):

        if cls._model is None:
            import torch
            from huggingface_hub import snapshot_download
            from omnivoice import OmniVoice

            # Prevent CPU thread oversubscription during request-thread inference on Windows.
            torch.set_num_threads(min(4, os.cpu_count() or 1))

            print("\nLoading OmniVoice model...\n")

            model_path = os.getenv("OMNIVOICE_MODEL_PATH") or snapshot_download(
                "k2-fsa/OmniVoice",
                revision="c5fdb5ccb189668d56333f77ba2629f4cd7535f4",
            )
            cls._model = OmniVoice.from_pretrained(
                model_path,
                device_map="cpu",
                dtype=torch.float32
            )

            print("\nOmniVoice Loaded Successfully!\n")

        return cls._model

    @classmethod
    def generate(
        cls,
        text: str,
        reference_audio: str,
        output_path: str,
        reference_text: str | None = None,
    ):

        import soundfile as sf

        model = cls.get_model()

        audio = model.generate(
            text=text,
            ref_audio=reference_audio,
            ref_text=reference_text,
        )

        Path(output_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        sf.write(
            output_path,
            audio[0],
            24000
        )

        return output_path
