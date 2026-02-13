export async function createSession() {
  const response = await fetch("/api/v1/sessions", {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error("Failed to create session");
  }
  return response.json();
}

export async function runTurn(sessionId, commands) {
  const response = await fetch(`/api/v1/sessions/${sessionId}/turn`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ commands }),
  });
  if (!response.ok) {
    const payload = await response.json();
    throw new Error(payload.detail || "Turn execution failed");
  }
  return response.json();
}

export function connectSessionSocket(sessionId, onState) {
  const protocol = window.location.protocol === "https:" ? "wss" : "ws";
  const socket = new WebSocket(
    `${protocol}://${window.location.host}/api/v1/sessions/${sessionId}/ws`,
  );
  socket.onmessage = (event) => {
    const message = JSON.parse(event.data);
    if (message.event === "state") {
      onState(message.payload);
    }
  };
  return socket;
}
