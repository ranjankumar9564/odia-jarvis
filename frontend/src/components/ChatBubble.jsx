function ChatBubble({ message }) {
  return (
    <article className={`chat-bubble ${message.role}`}>
      <span>{message.role === "assistant" ? "Odia Jarvis" : "You"}</span>
      <p>{message.text}</p>
    </article>
  );
}

export default ChatBubble;
