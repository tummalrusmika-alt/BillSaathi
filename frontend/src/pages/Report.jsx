
import { useEffect, useRef, useState } from "react";
import { generateSpeech } from "../services/billService";

function Report({ language = "en" }) {
  const [loading, setLoading] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [error, setError] = useState("");

  const audioRef = useRef(null);
  const audioUrlRef = useRef(null);

  const explanation =
    "Your hospital bill has been reviewed. Please verify the potential discrepancies before taking any action.";

  useEffect(() => {
    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }

      if (audioUrlRef.current) {
        URL.revokeObjectURL(audioUrlRef.current);
      }
    };
  }, []);

  async function handleListen() {
    if (language !== "en") {
      setError(
        "Voice explanations are not available in this language."
      );
      return;
    }

    setLoading(true);
    setError("");

    try {
      if (audioRef.current) {
        audioRef.current.pause();
      }

      if (audioUrlRef.current) {
        URL.revokeObjectURL(audioUrlRef.current);
      }

      const audioBlob = await generateSpeech(explanation, language);

      const audioUrl = URL.createObjectURL(audioBlob);
      audioUrlRef.current = audioUrl;

      const audio = new Audio(audioUrl);
      audioRef.current = audio;

      audio.onended = () => setPlaying(false);
      audio.onerror = () => {
        setPlaying(false);
        setError("Unable to play the generated audio.");
      };

      await audio.play();
      setPlaying(true);
    } catch (err) {
      setError(err.message || "Voice is unavailable right now.");
      setPlaying(false);
    } finally {
      setLoading(false);
    }
  }

  function handleStop() {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
    }

    setPlaying(false);
  }

  return (
    <div className="page">
      <h1>Bill Analysis Report</h1>

      <p>
        Review the potential discrepancies found in your bill.
      </p>

      <div className="summary">
        <h3>Calculation Differences</h3>
        <p>₹0.00</p>

        <h3>Worth Reviewing</h3>
        <p>₹0.00</p>
      </div>

      <p>No report generated yet. Confirm your bill first.</p>

      <button>Update Report</button>

      <div className="voice-controls">
        <button onClick={handleListen} disabled={loading || playing}>
          {loading ? "Generating voice..." : "🔊 Listen"}
        </button>

        <button onClick={handleStop} disabled={!playing}>
          Stop voice
        </button>

        {error && <p role="alert">{error}</p>}
      </div>
    </div>
  );
}

export default Report;
