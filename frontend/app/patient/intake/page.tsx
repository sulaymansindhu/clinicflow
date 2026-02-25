
"use client";
import { useState } from "react";
import { API_URL } from "../../lib/config";

export default function PatientIntake() {
  const [form, setForm] = useState({
    name: "", dob: "", mobile: "",
    reason: "new_symptom",
    chest_pain: false, shortness_of_breath: false, severe_headache: false, neurological_deficit: false, fever: false, rigors: false, confusion: false
  });
  const [res, setRes] = useState<any>(null);

  async function submit() {
    const r = await fetch(`${API_URL}/api/intake/submit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        clinic_slug: "demo",
        patient_name: form.name, dob: form.dob, mobile: form.mobile,
        reason: form.reason,
        answers: form
      })
    });
    setRes(await r.json());
  }

  return (
    <main className="p-6 max-w-xl mx-auto space-y-3">
      <h1 className="text-2xl font-bold">Patient Intake (Form)</h1>
      <input className="w-full border rounded px-3 py-2" placeholder="Full name" value={form.name} onChange={e=>setForm({...form, name:e.target.value})}/>
      <input className="w-full border rounded px-3 py-2" placeholder="DOB (YYYY-MM-DD)" value={form.dob} onChange={e=>setForm({...form, dob:e.target.value})}/>
      <input className="w-full border rounded px-3 py-2" placeholder="Mobile" value={form.mobile} onChange={e=>setForm({...form, mobile:e.target.value})}/>
      <label className="text-sm text-gray-700">Reason</label>
      <select className="w-full border rounded px-3 py-2" value={form.reason} onChange={e=>setForm({...form, reason:e.target.value})}>
        <option value="script">Prescription renewal</option>
        <option value="results">Results</option>
        <option value="new_symptom">New symptom</option>
        <option value="med_cert">Medical certificate</option>
      </select>
      <div>
        <p className="font-medium">Red flag screen (demo)</p>
        {["chest_pain","shortness_of_breath","severe_headache","neurological_deficit","fever","rigors","confusion"].map((k)=> (
          <label key={k} className="block text-sm">
            <input type="checkbox" className="mr-2" checked={(form as any)[k]} onChange={e=>setForm({...form, [k]: e.target.checked})}/>
            {k.replaceAll("_"," ")}
          </label>
        ))}
      </div>
      <button onClick={submit} className="rounded bg-green-600 text-white px-4 py-2">Submit</button>
      {res && <div className="mt-3 border rounded p-3">{res.ok? <>Risk: <b>{res.risk}</b> | Session #{res.session_id}</> : <span className="text-red-600">Error: {res.error}</span>}</div>}
    </main>
  );
}
