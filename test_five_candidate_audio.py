
import json
from pathlib import Path
from screening_ai.stt_service import FasterWhisperProvider

# Resolve paths relative to this Python file
BASE_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "test_audio"
OUTPUT_DIR = BASE_DIR / "reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

audio_files = [
    "candidate_01_strong.wav",
    "candidate_02_fresher.wav",
    "candidate_03_average.wav",
    "candidate_04_weak.wav",
    "candidate_05_experienced_hesitant.wav",
]


def main():
    print("Project directory:", BASE_DIR)
    print("Audio directory:", AUDIO_DIR)

    # Check all audio files before loading the model
    missing_files = [
        filename for filename in audio_files
        if not (AUDIO_DIR / filename).is_file()
    ]

    if missing_files:
        print("\nMissing audio files:")
        for filename in missing_files:
            print(" -", AUDIO_DIR / filename)

        raise FileNotFoundError(
            "Please place all five WAV files inside test_audio."
        )

    print("\nAll five audio files found.")

    # Load one shared model
    provider = FasterWhisperProvider(
        model_size="small",
        device="cpu",
        compute_type="int8"
    )

    results = []

    for filename in audio_files:
        audio_path = AUDIO_DIR / filename
        print(f"\nProcessing {filename}...")

        try:
            result = provider.transcribe(
                audio_path,
                language="en"
            )

            item = {
                "candidate": filename,
                "status": "success",
                "transcript": result.text,
                "language": result.language,
                "segments": result.to_dict()["segments"],
                "silence_detected": result.silence_detected
            }

            print("Transcript:", result.text)

        except Exception as error:
            item = {
                "candidate": filename,
                "status": "failed",
                "error": str(error)
            }
            print("Error:", error)

        results.append(item)

    output_file = OUTPUT_DIR / "FIVE_CANDIDATE_AUDIO_RESULTS.json"

    output_file.write_text(
        json.dumps(results, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\nResults saved:", output_file)


if __name__ == "__main__":
    main()
