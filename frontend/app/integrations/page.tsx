
"use client";
import { useState } from "react";
import { API_URL } from "../lib/config";

export default function Integrations(){
  const [form, setForm] = useState({ provider:"hotdoc", name:"Test Patient", dob:"2000-01-01", mobile:"0400000000", reason:"Medical certificate" });
  const [res, setRes] = useState<any>(null);

  const send = async ()=>{
    const r = await fetch(`${API_URL}/api/integrations/${form.provider}/checkin`, {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({ provider: form.provider, clinic_slug:"demo", patient_name: form.name, dob: form.dob, mobile: form.mobile, reason: form.reason })
    });
    setRes(await r.json());
  };

  return <main className="p-6 max-w-xl mx-auto space-y-3">
    <h1 className="text-2xl font-bold">Integrations Simulator</h1>
    <p className="text-gray-700 text-sm">Simulate external check-ins (HotDoc / Heidi). Creates a session, summary & pushes to dashboards live.</p>
    <label className="block text-sm">Provider
      <select className="w-full border rounded px-3 py-2" value={form.provider} onChange={e=>setForm({...form, provider:e.target.value})}>
        <option value="hotdoc">HotDoc</option>
        <option value="heidi">Heidi</option>
      </select>
    </label>
    <input className="w-full border rounded px-3 py-2" placeholder="Patient name" value={form.name} onChange={e=>setForm({...form, name:e.target.value})}/>
    <input className="w-full border rounded px-3 py-2" placeholder="DOB (YYYY-MM-DD)" value={form.dob} onChange={e=>setForm({...form, dob:e.target.value})}/>
    <input className="w-full border rounded px-3 py-2" placeholder="Mobile" value={form.mobile} onChange={e=>setForm({...form, mobile:e.target.value})}/>
    <input className="w-full border rounded px-3 py-2" placeholder="Reason" value={form.reason} onChange={e=>setForm({...form, reason:e.target.value})}/>
    <button onClick={send} className="rounded bg-green-600 text-white px-4 py-2">Send Check-in</button>
    {res && <div className="mt-3 border rounded p-3">{res.ok? <>Created session #{res.session_id} (risk: {res.risk})</> : <span className="text-red-600">Error</span>}</div>}
  </main>
}
