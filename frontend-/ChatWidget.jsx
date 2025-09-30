// ChatWidget.jsx (React)
import React, {useState} from "react";
import axios from "axios";

export default function ChatWidget({apiUrl = "http://localhost:8000/api/query"}) {
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);

  async function send() {
    if (!text.trim()) return;
    const q = text.trim();
    setMessages(prev => [...prev, {from: "user", text: q}]);
    setText("");
    setLoading(true);
    try {
      const resp = await axios.post(apiUrl, {question: q});
      const ans = resp.data.answer;
      const sources = resp.data.sources || [];
      setMessages(prev => [...prev, {from: "bot", text: ans, sources}]);
    } catch (e) {
      setMessages(prev => [...prev, {from: "bot", text: "Error contacting server."}]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{width: 360, border: "1px solid #ddd", borderRadius: 8, padding: 12, fontFamily: 'Arial, sans-serif'}}>
      <div style={{height: 360, overflowY: "auto", marginBottom: 8}}>
        {messages.map((m, i) => (
          <div key={i} style={{margin: "8px 0", textAlign: m.from === "user" ? "right" : "left"}}>
            <div style={{display: "inline-block", maxWidth: "85%", padding: 8, borderRadius: 6, background: m.from === "user" ? "#007bff" : "#f1f1f1", color: m.from === "user" ? "#fff" : "#000"}}>
              <div>{m.text}</div>
              {m.sources && m.sources.length > 0 && (
                <div style={{marginTop: 6, fontSize: 12, color: "#444"}}>
                  <strong>Sources:</strong>
                  <ul>
                    {m.sources.map((s, idx) => <li key={idx}><a href={s.doc_url} target="_blank" rel="noreferrer">{s.title}</a></li>)}
                  </ul>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      <div style={{display:"flex", gap:8}}>
        <input value={text} onChange={e=>setText(e.target.value)} style={{flex:1, padding:8}} placeholder="Ask about MOSDAC..." />
        <button onClick={send} disabled={loading} style={{padding: "8px 12px"}}>Send</button>
      </div>
    </div>
  );
}
