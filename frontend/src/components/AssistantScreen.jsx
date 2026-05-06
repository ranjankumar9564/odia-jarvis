import { PhoneCall, SendHorizontal, Sparkles, Square } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";

import {
  clearChatHistory,
  getChatHistory,
  sendChatMessage,
  synthesizeSpeech,
} from "../services/api";
import ChatBubble from "./ChatBubble";
import MicButton from "./MicButton";
import ReelMode from "./ReelMode";

const demoPrompts = [
  { label: "Jay Jagannath", text: "Jay Jagannath" },
  { label: "Mood kharap", text: "Mood kharap achhi, motivate kara" },
  { label: "GF advice", text: "My girlfriend is angry, what should I do?" },
  { label: "Dalma recipe", text: "Tell me an Odia recipe for dalma" },
  { label: "Call demo", text: "call 9876543210" },
  { label: "GK question", text: "GK: What is the capital of Odisha?" },
];

const SpeechRecognition =
  window.SpeechRecognition || window.webkitSpeechRecognition || null;

const starterMessages = [
  {
    id: crypto.randomUUID(),
    role: "assistant",
    text: "Jay Jagannath. Mu Odia Jarvis, Odisha ra voice assistant.",
  },
];

function AssistantScreen() {
  const [messages, setMessages] = useState(starterMessages);
  const [input, setInput] = useState("");
  const [assistantState, setAssistantState] = useState("idle");
  const [reelMode, setReelMode] = useState(false);
  const [pendingCall, setPendingCall] = useState(null);
  const recognitionRef = useRef(null);
  const chatEndRef = useRef(null);
  const audioRef = useRef(null);

  const statusText = useMemo(() => {
    if (assistantState === "listening") return "Listening...";
    if (assistantState === "thinking") return "Thinking...";
    if (assistantState === "generatingVoice") return "Generating voice...";
    if (assistantState === "speaking") return "Speaking...";
    return "Tap mic and speak";
  }, [assistantState]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    getChatHistory()
      .then((history) => {
        if (!history.length) {
          return;
        }

        setMessages(
          history.map((item, index) => ({
            id: `${item.timestamp}-${index}`,
            role: item.role,
            text: item.message,
          })),
        );
      })
      .catch((error) => {
        console.error("Failed to load Odia Jarvis history", error);
      });
  }, []);

  useEffect(() => {
    if (!SpeechRecognition) {
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      handleSend(transcript);
    };

    recognition.onerror = () => {
      setAssistantState("idle");
      addMessage("assistant", "Mic access problem hela. Permission check kara.");
    };

    recognition.onend = () => {
      setAssistantState((currentState) =>
        currentState === "listening" ? "idle" : currentState,
      );
    };

    recognitionRef.current = recognition;
  }, []);

  function addMessage(role, text) {
    setMessages((currentMessages) => [
      ...currentMessages,
      { id: crypto.randomUUID(), role, text },
    ]);
  }

  async function playAssistantVoice(text) {
    setAssistantState("generatingVoice");

    try {
      const tts = await withTimeout(synthesizeSpeech(text), 5000);
      if (tts.provider === "sarvam" && tts.audioUrl) {
        console.log("[FRONTEND TTS] Playing Sarvam audio");
        playAudio(tts.audioUrl);
        return;
      }

      console.log("[FRONTEND TTS] Browser fallback used");
    } catch (error) {
      console.error("TTS failed, using browser speechSynthesis", error);
      console.log("[FRONTEND TTS] Browser fallback used");
    }

    speakWithBrowser(text);
  }

  function playAudio(audioUrl) {
    stopSpeaking();
    const audio = new Audio(audioUrl);
    audioRef.current = audio;
    audio.onended = () => {
      audioRef.current = null;
      setAssistantState("idle");
    };
    audio.onerror = () => {
      audioRef.current = null;
      setAssistantState("idle");
    };
    setAssistantState("speaking");
    audio.play().catch((error) => {
      console.error("Audio playback failed", error);
      audioRef.current = null;
      setAssistantState("idle");
    });
  }

  function speakWithBrowser(text) {
    if (!window.speechSynthesis) {
      setAssistantState("idle");
      return;
    }

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-IN";
    utterance.rate = 0.95;
    utterance.pitch = 1.02;
    utterance.onend = () => setAssistantState("idle");
    utterance.onerror = () => setAssistantState("idle");
    setAssistantState("speaking");
    window.speechSynthesis.speak(utterance);
  }

  function stopSpeaking() {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
      audioRef.current = null;
    }

    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }

    setAssistantState("idle");
  }

  function withTimeout(promise, timeoutMs) {
    return Promise.race([
      promise,
      new Promise((_, reject) => {
        window.setTimeout(() => reject(new Error("TTS timed out")), timeoutMs);
      }),
    ]);
  }

  async function handleSend(text) {
    const prompt = text.trim();
    if (!prompt || assistantState === "thinking") {
      return;
    }

    setInput("");
    setPendingCall(null);
    addMessage("user", prompt);
    setAssistantState("thinking");

    try {
      const response = await sendChatMessage(prompt);
      addMessage("assistant", response.replyText);

      if (response.action?.type === "CALL") {
        setPendingCall(response.action.phoneNumber);
        setAssistantState("idle");
      } else {
        playAssistantVoice(response.replyText);
      }
    } catch (error) {
      const message = error.message || "Backend connect hela nahi.";
      addMessage("assistant", message);
      setAssistantState("idle");
    }
  }

  function handleMicPress() {
    if (!recognitionRef.current) {
      addMessage("assistant", "Browser speech recognition support nahi. Chrome use kara.");
      return;
    }

    if (assistantState === "listening") {
      recognitionRef.current.stop();
      setAssistantState("idle");
      return;
    }

    setPendingCall(null);
    setAssistantState("listening");
    recognitionRef.current.start();
  }

  function confirmCall() {
    if (pendingCall) {
      window.location.href = `tel:${pendingCall}`;
    }
  }

  async function handleClearChat() {
    try {
      await clearChatHistory();
      setMessages(starterMessages);
      setPendingCall(null);
      stopSpeaking();
    } catch (error) {
      console.error("Failed to clear Odia Jarvis history", error);
      addMessage("assistant", "Chat clear hela nahi. Backend check kara.");
    }
  }

  return (
    <main className={`assistant-screen ${reelMode ? "reel-mode" : ""}`}>
      <header className="top-bar">
        <div>
          <span className="status-pill">
            <Sparkles size={15} aria-hidden="true" />
            Odisha AI
          </span>
          <h1>Odia Jarvis</h1>
        </div>
        <div className="top-actions">
          <button className="clear-button" type="button" onClick={handleClearChat}>
            Clear Chat
          </button>
          <ReelMode enabled={reelMode} onChange={setReelMode} />
        </div>
      </header>

      <section className="hero-orbit" aria-label="Voice assistant">
        <div className={`waveform ${assistantState}`} aria-hidden="true">
          <span />
          <span />
          <span />
          <span />
          <span />
        </div>
        <MicButton
          state={assistantState}
          supported={Boolean(SpeechRecognition)}
          onPress={handleMicPress}
        />
        <p className="state-text">{statusText}</p>
        {assistantState === "speaking" && (
          <button className="stop-speaking" type="button" onClick={stopSpeaking}>
            <Square size={16} aria-hidden="true" />
            Stop Speaking
          </button>
        )}
      </section>

      <section className="demo-grid" aria-label="Quick demo prompts">
        {demoPrompts.map((prompt) => (
          <button
            key={prompt.label}
            type="button"
            onClick={() => handleSend(prompt.text)}
            disabled={assistantState === "thinking" || assistantState === "speaking"}
          >
            {prompt.label}
          </button>
        ))}
      </section>

      <section className="chat-stream" aria-label="Conversation">
        {messages.map((message) => (
          <ChatBubble key={message.id} message={message} />
        ))}
        <div ref={chatEndRef} />
      </section>

      {pendingCall && (
        <section className="call-confirm" aria-label="Call confirmation">
          <span>Call {pendingCall}?</span>
          <button type="button" onClick={confirmCall}>
            <PhoneCall size={18} aria-hidden="true" />
            Confirm
          </button>
        </section>
      )}

      <form
        className="composer"
        onSubmit={(event) => {
          event.preventDefault();
          handleSend(input);
        }}
      >
        <input
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Type or use mic..."
        />
        <button
          type="submit"
          disabled={!input.trim() || assistantState === "thinking"}
          aria-label="Send"
          title="Send"
        >
          <SendHorizontal size={22} aria-hidden="true" />
        </button>
      </form>
    </main>
  );
}

export default AssistantScreen;
