const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function requestJson(url, options) {
  try {
    const response = await fetch(url, options);

    if (!response.ok) {
      const errorText = await response.text();
      console.error("Odia Jarvis API error", {
        url,
        status: response.status,
        statusText: response.statusText,
        body: errorText,
      });
      throw new Error(`Odia Jarvis backend returned ${response.status}.`);
    }

    return response.json();
  } catch (error) {
    console.error("Odia Jarvis backend request failed", {
      url,
      message: error.message,
      error,
    });
    throw new Error("Odia Jarvis backend is not responding.");
  }
}

export async function getChatHistory() {
  return requestJson(`${API_BASE_URL}/api/history`);
}

export async function clearChatHistory() {
  return requestJson(`${API_BASE_URL}/api/history`, {
    method: "DELETE",
  });
}

export async function sendChatMessage(text) {
  return requestJson(`${API_BASE_URL}/api/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text, language: "or-IN" }),
  });
}

export async function synthesizeSpeech(text) {
  const result = await requestJson(`${API_BASE_URL}/api/tts`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text }),
  });

  if (result.audioUrl?.startsWith("/")) {
    return {
      ...result,
      audioUrl: `${API_BASE_URL}${result.audioUrl}`,
    };
  }

  return result;
}
