
"use client";
import { useEffect, useState } from "react";
import { connectUpdates } from "../lib/ws";
import { API_URL } from "../lib/config";

type P = { id:number, name:string, reason:string, status:string, risk:"green"|"amber"|"red" };

export default function GPDashboard(){
  const [list, setList] = useState<P[]>([]);

  const load = async ()=>{
    const r = await fetch(`${API_URL}/api/dashboard/waiting?clinic=demo`);
    const d = await r.json();
    setList(d.patients);
  };

  useEffect(()=>{
    load();
    const ws = connectUpdates(load);
    const t = setInterval(load, 10000);
    return ()=>{ ws?.close(); clearInterval(t); };
  }, []);

  const badge=(r:P["risk"])=>({green:"bg-green-100 text-green-700",amber:"bg-amber-100 text-amber-700",red:"bg-red-100 text-red-700"}[r]);

  const sorted = [...list].sort((a,b)=>{
    const pr = (x:P)=> x.risk==="red"?0: x.risk==="amber"?1:2;
    return pr(a)-pr(b);
  });

  const updateStatus = async (id:number, status:"in_room"|"done"|"waiting")=>{
    await fetch(`${API_URL}/api/dashboard/session/${id}/status`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({status})});
    await load();
  };

  const copySOAP = async (id:number)=>{
    const r = await fetch(`${API_URL}/api/dashboard/session/${id}/summary`);
    const d = await r.json();
    if(d.ok && d.soap){
      await navigator.clipboard.writeText(d.soap);
      alert("SOAP note copied to clipboard.");
    } else {
      alert("No summary available yet.");
    }
  };

  const exportPayload = async (id:number, type:"bestpractice"|"medicaldirector")=>{
    const r = await fetch(`${API_URL}/api/export/${type}/${id}`);
    const d = await r.json();
    const file = new Blob([JSON.stringify(d, null, 2)], {type:"application/json"});
    const url = URL.createObjectURL(file);
    const a = document.createElement("a"); a.href = url; a.download = `${type}-session-${id}.json`; a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <main className="p-6 max-w-6xl mx-auto space-y-4">
      <h1 className="text-2xl font-bold">GP Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {sorted.map(p=>(
          <div key={p.id} className="rounded-2xl border p-4 shadow-sm">
            <div className="flex items-start justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <p className="text-lg font-semibold">{p.name}</p>
                  <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${badge(p.risk)}`}>{p.risk.toUpperCase()}</span>
                </div>
                <p className="text-sm text-gray-600">{p.reason}</p>
                <p className="text-xs text-gray-600 mt-1">Status: {p.status}</p>
              </div>
              <div className="flex flex-wrap gap-2">
                <button className="rounded-xl border px-3 py-1 text-xs hover:bg-gray-50" onClick={()=>updateStatus(p.id,"in_room")}>Bring In</button>
                <button className="rounded-xl border px-3 py-1 text-xs hover:bg-gray-50" onClick={()=>updateStatus(p.id,"waiting")}>Send to Nurse</button>
                <button className="rounded-xl bg-green-600 px-3 py-1 text-xs text-white" onClick={()=>updateStatus(p.id,"done")}>Mark Done</button>
                <button className="rounded-xl border px-3 py-1 text-xs hover:bg-gray-50" onClick={()=>copySOAP(p.id)}>Copy SOAP</button>
                <div className="relative">
                  <button className="rounded-xl border px-3 py-1 text-xs hover:bg-gray-50">Export ▼</button>
                  <div className="absolute z-10 mt-1 hidden group-hover:block"></div>
                  <div className="mt-1 flex gap-2 text-xs">
                    <button className="underline" onClick={()=>exportPayload(p.id,"bestpractice")}>Best Practice</button>
                    <button className="underline" onClick={()=>exportPayload(p.id,"medicaldirector")}>Medical Director</button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </main>
  );
}
