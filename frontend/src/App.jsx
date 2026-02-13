import { useEffect, useRef, useState } from "react";
import { connectSessionSocket, createSession, runTurn } from "./api";
import { createPhaserGame } from "./phaserGame";

const EMPTY_COMMAND = {
  type: "move",
  entity_id: "",
  dx: 1,
  dy: 0,
};

export default function App() {
  const [session, setSession] = useState(null);
  const [command, setCommand] = useState(EMPTY_COMMAND);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("Connecting...");
  const canvasContainerRef = useRef(null);
  const phaserRef = useRef(null);
  const socketRef = useRef(null);

  useEffect(() => {
    let mounted = true;
    async function bootstrap() {
      try {
        const state = await createSession();
        if (!mounted) {
          return;
        }
        setSession(state);
        setStatus("Session ready");
      } catch (nextError) {
        setError(nextError.message);
      }
    }
    bootstrap();
    return () => {
      mounted = false;
    };
  }, []);

  useEffect(() => {
    if (!session || !canvasContainerRef.current) {
      return;
    }

    if (!phaserRef.current) {
      phaserRef.current = createPhaserGame(canvasContainerRef.current, session);
    } else {
      phaserRef.current.updateState(session);
    }
  }, [session]);

  useEffect(() => {
    if (!session?.session_id) {
      return;
    }

    socketRef.current?.close();
    socketRef.current = connectSessionSocket(session.session_id, (state) => {
      setSession(state);
      setStatus("Live updates connected");
    });

    return () => {
      socketRef.current?.close();
    };
  }, [session?.session_id]);

  useEffect(() => {
    return () => {
      phaserRef.current?.destroy();
    };
  }, []);

  async function submitTurn(event) {
    event.preventDefault();
    if (!session) {
      return;
    }
    setError("");
    try {
      const commandPayload = {
        type: command.type,
        entity_id: Number(command.entity_id),
        dx: Number(command.dx),
        dy: Number(command.dy),
      };
      const nextState = await runTurn(session.session_id, [commandPayload]);
      setSession(nextState);
      setStatus("Turn processed");
    } catch (nextError) {
      setError(nextError.message);
    }
  }

  return (
    <main className="app">
      <header className="header">
        <h1>retro-civ web client</h1>
        <p>{status}</p>
        {session && <p>Turn: {session.turn}</p>}
        {session?.winner && <p>Winner: {session.winner}</p>}
      </header>

      <section className="panel">
        <form onSubmit={submitTurn}>
          <label>
            Unit ID
            <input
              value={command.entity_id}
              onChange={(event) =>
                setCommand((prev) => ({ ...prev, entity_id: event.target.value }))
              }
              required
            />
          </label>
          <label>
            dx
            <input
              type="number"
              value={command.dx}
              onChange={(event) =>
                setCommand((prev) => ({ ...prev, dx: event.target.value }))
              }
            />
          </label>
          <label>
            dy
            <input
              type="number"
              value={command.dy}
              onChange={(event) =>
                setCommand((prev) => ({ ...prev, dy: event.target.value }))
              }
            />
          </label>
          <button type="submit">Run Turn</button>
        </form>
        {error && <p className="error">{error}</p>}
      </section>

      <section className="canvas" ref={canvasContainerRef} />
    </main>
  );
}
