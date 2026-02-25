
"use client";
import { useState } from "react";
import { API_URL } from "../lib/config";

export default function Admin(){
  const [slug, setSlug] = useState("demo");
  const [key, setKey] = useState("demo-key");
  const [msg, setMsg] = useState("");

  const bootstrap = async ()=>{
    const r = await fetch(`${API_URL}/api/admin/bootstrap`, {method:"POST"});
    const d = await r.json();
    setMsg(d.created? "Demo clinic created." : "Demo clinic already exists.");
  };

  const login = async ()=>{
    const r = await fetch(`${API_URL}/api/auth/login`, {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({clinic_slug:slug, api_key:key})});
    const d = await r.json();
    if(d.ok){
      localStorage.setItem("clinic_slug", slug);
      localStorage.setItem("api_key", key);
      setMsg(`Logged in to ${d.clinic.name}`);
    } else {
      setMsg("Login failed.");
    }
  };

  return <main className="p-6 max-w-xl mx-auto space-y-3">
    <h1 className="text-2xl font-bold">Admin</h1>
    <div className="space-y-2 border rounded p-3">
      <p className="font-medium">Demo Clinic</p>
      <button onClick={bootstrap} className="rounded bg-black text-white px-3 py-1 text-sm">Create/Ensure Demo</button>
    </div>
    <div className="space-y-2 border rounded p-3">
      <p className="font-medium">Login (stores in localStorage)</p>
      <input className="w-full border rounded px-3 py-2" placeholder="Clinic slug" value={slug} onChange={e=>setSlug(e.target.value)}/>
      <input className="w-full border rounded px-3 py-2" placeholder="API key" value={key} onChange={e=>setKey(e.target.value)}/>
      <button onClick={login} className="rounded bg-green-600 text-white px-3 py-1 text-sm">Login</button>
    </div>
    {msg && <div className="border rounded p-3">{msg}</div>}
  </main>
}
