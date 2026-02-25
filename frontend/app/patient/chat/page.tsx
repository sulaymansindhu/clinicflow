
"use client";
import { useState } from "react";
import { API_URL } from "../../lib/config";

type Msg = { role: "user"|"assistant"|"system", content: string };

export default function PatientChatbot() {
  const [chatId, setChatId] = useState<string | undefined>();
  const [messages, setMessages] = useState<Msg[]>([
    { role: "assistant", content: "Hello! I’m here to prepare your GP visit. Briefly tell me why you’re here today." }
  ]);
  const [input, setInput] = useState("");
  const [ident, setIdent] = useState({ name: "", dob: "", mobile: "" });

  const send = async () => {
    if (!input.trim()) return;
    const res = await fetch(`${API_URL}/api/chat/message`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ clinic_slug:"demo", chat_session_id: chatId, messages: [{ role: "user", content: input }] })
    });
    const data = await res.json();
    setChatId(data.chat_session_id);
    setMessages(prev => [...prev, { role: "user", content: input }, { role: "assistant", content: data.reply }]);
    setInput("");
  };

  const finalise = async () => {
    if (!chatId) return;
    const res = await fetch(`${API_URL}/api/chat/finalise`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ clinic_slug:"demo", chat_session_id: chatId, patient_name: ident.name, dob: ident.dob, mobile: ident.mobile })
    });
    const data = await res.json();
    setMessages(prev => [...prev, { role: "assistant", content: `Summary created. Risk: ${data.risk}. Session #${data.session_id}.` }]);
  };

  return (
    <main className="p-6 max-w-xl mx-auto space-y-3">
      <h1 className="text-2xl font-bold">Patient Chatbot</h1>
      <div className="border rounded p-4 h-96 overflow-y-auto bg-gray-50">
        {messages.map((m,i)=> (
          <div key={i} className={`mb-2 ${m.role === "user" ? "text-right" : "text-left"}`}>
            <span className={`inline-block px-3 py-2 rounded-lg ${m.role === "user" ? "bg-green-600 text-white" : "bg-white border"}`}>
              {m.content}
            </span>
          </div>
        ))}
      </div>
      <div className="flex gap-2">
        <input className="flex-1 border rounded px-3 py-2" placeholder="Type here..." value={input} onChange={e=>setInput(e.target.value)} onKeyDown={e=> e.key==="Enter" && send()} />
        <button className="bg-green-600 text-white px-4 py-2 rounded" onClick={send}>Send</button>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
        <input className="border rounded px-3 py-2" placeholder="Full name" value={ident.name} onChange={e=>setIdent({...ident, name:e.target.value})}/>
        <input className="border rounded px-3 py-2" placeholder="DOB (YYYY-MM-DD)" value={ident.dob} onChange={e=>setIdent({...ident, dob:e.target.value})}/>
        <input className="border rounded px-3 py-2" placeholder="Mobile" value={ident.mobile} onChange={e=>setIdent({...ident, mobile:e.target.value})}/>
      </div>
      <button className="rounded bg-black text-white px-4 py-2" onClick={finalise}>Finalize & Create Summary</button>
    </main>
  );
}
