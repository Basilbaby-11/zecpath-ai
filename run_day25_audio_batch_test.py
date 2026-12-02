
import json
from pathlib import Path

from screening_ai.stt_service import FasterWhisperProvider
from intent_engine import AnswerUnderstandingEngine

AUDIO_DIR = Path("test_audio")
OUTPUT_DIR = Path("reports")

FILES = {
    "candidate_01_strong.wav": (
        "Tell me about an AI or machine-learning model you have built, "
        "including the problem, data, approach and how you evaluated it."
    ),

    "candidate_02_fresher.wav": (
        "Which machine-learning or deep-learning methods have you used, "
        "and how did you decide which method was appropriate?"
    ),

    "candidate_03_average.wav": (
        "How would you monitor an AI model after deployment and identify "
        "data drift or a drop in performance?"
    ),

    "candidate_04_weak.wav": (
        "Can you describe an AI project you have worked on and explain "
        "your technical contribution?"
    ),

    "candidate_05_experienced_hesitant.wav": (
        "Describe your professional AI experience, the models you have "
        "worked with, and how you evaluate and monitor them."
    ),
}

def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    provider = FasterWhisperProvider(
        model_size="small",
        device="cpu",
        compute_type="int8"
    )

    engine = AnswerUnderstandingEngine()
    results = []

    for filename, question in FILES.items():
        audio_path = AUDIO_DIR / filename

        print(f"\nProcessing: {filename}")

        if not audio_path.is_file():
            print(f"ERROR: Missing {audio_path}")
            continue

        try:
            stt_result = provider.transcribe(
                audio_path,
                language="en"
            )

            understanding = engine.understand_stt_result(
                stt_result,
                question=question,
                question_id=filename.replace(".wav", "")
            )

            item = {
                "audio_file": filename,
                "question": question,
                "stt_result": stt_result.to_dict(),
                "understanding_result": understanding,
                "status": "success"
            }

            print("Transcription:", stt_result.text)
            print("Day 25 result:", understanding)

        except Exception as exc:
            item = {
                "audio_file": filename,
                "status": "failed",
                "error": str(exc)
            }
            print("FAILED:", exc)

        results.append(item)

    output_file = OUTPUT_DIR / "DAY25_REAL_AUDIO_TEST_OUTPUT.json"
    output_file.write_text(
        json.dumps(results, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"\nResults saved to: {output_file}")

if __name__ == "__main__":
    main()
