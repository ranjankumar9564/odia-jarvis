import { Mic, Square } from "lucide-react";

function MicButton({ state, supported, onPress }) {
  const active = state === "listening";

  return (
    <button
      className={`mic-orb ${active ? "listening" : ""}`}
      type="button"
      onClick={onPress}
      disabled={!supported || state === "thinking" || state === "speaking"}
      aria-label={active ? "Stop listening" : "Start listening"}
      title={supported ? "Voice input" : "Speech recognition not supported"}
    >
      <span className="orb-ring" />
      {active ? <Square size={34} aria-hidden="true" /> : <Mic size={40} aria-hidden="true" />}
    </button>
  );
}

export default MicButton;
