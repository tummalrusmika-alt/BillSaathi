
from pathlib import Path
import pyttsx3

SAMPLES_DIR = Path(__file__).parent / "samples"
SAMPLES_DIR.mkdir(parents=True, exist_ok=True)

demo_text = """
BillSaathi has identified a potential calculation difference
in your hospital bill.

The quantity multiplied by the rate does not match
the amount printed on the bill.

Please check this entry against your original hospital bill.
This is a potential discrepancy, not a confirmed error.

Some differences may have a valid explanation.
Please contact your hospital billing department
if you need clarification.
"""

engine = pyttsx3.init()
engine.setProperty("rate", 145)
engine.setProperty("volume", 1.0)

output_path = SAMPLES_DIR / "sample_en.wav"

engine.save_to_file(demo_text, str(output_path))
engine.runAndWait()
engine.stop()

print("Demo audio generated successfully!")
print(output_path)
