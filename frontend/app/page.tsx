
import Link from "next/link";
export default function Home(){
  return (
    <main className="mx-auto max-w-3xl p-6 space-y-6">
      <h1 className="text-3xl font-bold">ClinicFlow AI</h1>
      <p className="text-gray-700">v6: Multi-clinic, API key auth, PMS export stubs, HotDoc/Heidi webhooks.</p>
      <ul className="list-disc pl-5 space-y-1">
        <li><Link className="text-green-700 hover:underline" href="/patient/intake">Patient Intake (Form)</Link></li>
        <li><Link className="text-green-700 hover:underline" href="/patient/chat">Patient Intake (Chatbot)</Link></li>
        <li><Link className="text-green-700 hover:underline" href="/reception">Reception Board</Link></li>
        <li><Link className="text-green-700 hover:underline" href="/gp">GP Dashboard</Link></li>
        <li><Link className="text-green-700 hover:underline" href="/integrations">Integrations (simulate HotDoc/Heidi)</Link></li>
        <li><Link className="text-green-700 hover:underline" href="/admin">Admin</Link></li>
      </ul>
    </main>
  )
}
