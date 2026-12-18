import { useEffect, useRef, useState } from "react";
import { createTaskFromVoice } from "../services/api";

export default function VoiceInput({ onTaskCreated }) {
  const [transcript, setTranscript] = useState("");
  const [isListening, setIsListening] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");
  const recognitionRef = useRef(null);
  const hasResultRef = useRef(false);
  const hasErrorRef = useRef(false);

  const SpeechRecognition =
    typeof window !== "undefined" &&
    (window.SpeechRecognition || window.webkitSpeechRecognition);

  useEffect(() => {
    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
    };
  }, []);

  const handleToggleListening = () => {
    setError("");
    setSuccessMessage("");

    if (!SpeechRecognition) {
      setError(
        "Speech recognition is not supported in this browser. Please use Chrome or Edge, or type your task below."
      );
      return;
    }

    if (isListening && recognitionRef.current) {
      recognitionRef.current.stop();
      setIsListening(false);
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = true;
    recognition.continuous = false;

    hasResultRef.current = false;
    hasErrorRef.current = false;

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onresult = (event) => {
      hasResultRef.current = true;
      let combined = "";
      for (let i = 0; i < event.results.length; i += 1) {
        combined += event.results[i][0].transcript;
      }
      setTranscript(combined.trim());
    };

    recognition.onnomatch = () => {
      hasErrorRef.current = true;
      setError("Speech was detected but could not be recognized. Please try again.");
    };

    recognition.onerror = (event) => {
      hasErrorRef.current = true;
      setIsListening(false);
      if (event.error === "not-allowed") {
        setError("Microphone permission was denied. Please allow microphone access.");
      } else if (event.error === "no-speech") {
        setError("No speech was detected. Please try again.");
      } else if (event.error === "network") {
        setError(
          "Speech recognition network error: could not reach the browser's speech service. Check your internet/VPN connection, use Google Chrome (not Brave/Chromium without speech keys), or type your task below."
        );
      } else {
        setError(`Speech recognition error: ${event.error}`);
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      if (!hasResultRef.current && !hasErrorRef.current) {
        setError(
          "No speech was captured. Make sure your microphone is unmuted and selected as the default input in Chrome (Settings → Privacy and security → Site settings → Microphone) and your OS sound settings."
        );
      }
    };

    recognitionRef.current = recognition;
    recognition.start();
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setSuccessMessage("");

    const trimmed = transcript.trim();
    if (!trimmed) {
      setError("Please speak or enter a task instruction before submitting.");
      return;
    }

    setIsSubmitting(true);
    try {
      const createdTask = await createTaskFromVoice(trimmed);
      setSuccessMessage(`Task "${createdTask.title}" created for ${createdTask.assignee_name}.`);
      setTranscript("");
      if (onTaskCreated) {
        onTaskCreated();
      }
    } catch (err) {
      setError(err.message || "Failed to create task.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <section className="card">
      <h2 className="section-title">Voice Input</h2>

      <div className="voice-controls">
        <button
          type="button"
          className={`btn ${isListening ? "btn-recording" : "btn-primary"}`}
          onClick={handleToggleListening}
          disabled={isSubmitting}
        >
          <span aria-hidden="true">{isListening ? "⏹" : "🎤"}</span>
          {isListening ? "Stop Listening" : "Speak Task"}
        </button>

        <span className={`status-pill ${isListening ? "listening" : ""}`}>
          {isListening
            ? "Listening... speak your task clearly"
            : "Click 'Speak Task' or type below"}
        </span>
      </div>

      <form onSubmit={handleSubmit}>
        <textarea
          className="transcript-textarea"
          value={transcript}
          onChange={(e) => setTranscript(e.target.value)}
          placeholder='Example: "Assign Rahul to complete API integration by Friday with high priority."'
          disabled={isSubmitting}
          aria-label="Task transcript"
        />

        <div className="actions-row">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => {
              setTranscript("");
              setError("");
              setSuccessMessage("");
            }}
            disabled={isSubmitting || !transcript}
          >
            Clear
          </button>

          <button
            type="submit"
            className="btn btn-primary"
            disabled={isSubmitting || !transcript.trim()}
          >
            {isSubmitting ? "Creating Task..." : "Create Task"}
          </button>
        </div>
      </form>

      {error && <div className="alert alert-error">{error}</div>}
      {successMessage && <div className="alert alert-success">{successMessage}</div>}
    </section>
  );
}
