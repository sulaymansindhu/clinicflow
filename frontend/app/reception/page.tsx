
"use client";
import { useEffect, useState } from "react";
import { connectUpdates } from "../lib/ws";
import { API_URL } from "../lib/config";

type P = { id:number, name:string, reason:string, status:string, risk:string };

export default function ReceptionBoard() {
  const [list, setList] = useState<P[]>([]);

  const load = async ()=> {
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

  return (
    <main className="p-6 max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Reception Waiting Room Board</h1>
      <div className="space-y-2">
        {list.map(p => (
          <div key={p.id} className={`rounded border p-3 ${p.risk==='red' ? 'border-red-600' : p.risk==='amber' ? 'border-amber-500' : 'border-gray-300'}`}>
            <div className="flex justify-between">
              <div><p className="font-medium">{p.name}</p><p className="text-sm text-gray-600">{p.reason}</p></div>
              <span className={`px-2 py-1 rounded text-white ${p.risk==='red'?'bg-red-600':p.risk==='amber'?'bg-amber-500':'bg-green-600'}`}>{p.risk}</span>
            </div>
            <div className="text-xs text-gray-600 mt-1">Status: {p.status}</div>
          </div>
        ))}
      </div>
    </main>
  );
}
