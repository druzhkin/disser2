// src/components/layout/LogConsole.tsx

import { useEffect, useState, useRef } from "react";
import { getLogs } from "../../services/api";

export default function LogConsole() {
  const [open, setOpen] = useState(true);
  const [logs, setLogs] = useState<any[]>([]);
  const [filter, setFilter] = useState("all");
  const logsEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const tick = () => {
      const allLogs = getLogs();
      setLogs(allLogs.slice(-50));
    };
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);

  useEffect(() => {
    if (logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [logs]);

  const filteredLogs = logs
    .filter(l => filter === "all" || l.dir === filter)
    .reverse(); // последние сверху

  return (
    <div style={{
      position: "fixed", right: 12, bottom: 12, width: open ? 420 : 120, height: open ? 280 : 40,
      background: "#111", color: "#ddd", border: "1px solid #333", borderRadius: 8, fontSize: 12, zIndex: 9999,
      overflow: "hidden", boxShadow: "0 8px 20px rgba(0,0,0,0.4)"
    }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "6px 8px", background: "#1b1b1b" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
          <strong>API Logs</strong>
          {open && (
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              style={{ fontSize: "11px", padding: "2px 4px", background: "#333", color: "#ddd", border: "1px solid #555" }}
            >
              <option value="all">all</option>
              <option value="req">req</option>
              <option value="res">res</option>
              <option value="err">err</option>
            </select>
          )}
        </div>
        <button onClick={() => setOpen(!open)} style={{ color: "#ddd", background: "transparent", border: "none", cursor: "pointer" }}>
          {open ? "▾" : "▴"}
        </button>
      </div>
      {open && (
        <div style={{ padding: 8, height: 240, overflow: "auto", whiteSpace: "pre-wrap" }}>
          {filteredLogs.map((l, i) => (
            <div key={i} style={{ marginBottom: 6, borderBottom: "1px dashed #333", paddingBottom: 4 }}>
              <div>
                <b>{l.dir?.toUpperCase() || "LOG"}</b> {l.status ? `(${l.status})` : ""} {l.method ? l.method.toUpperCase() : ""} {l.url || ""}
              </div>
              {l.durationMs !== undefined && <div>⏱ {l.durationMs} ms</div>}
              {l.snippet && <div>↳ {l.snippet}</div>}
              {l.message && <div>⚠ {l.message}</div>}
            </div>
          ))}
          <div ref={logsEndRef} />
        </div>
      )}
    </div>
  );
}
