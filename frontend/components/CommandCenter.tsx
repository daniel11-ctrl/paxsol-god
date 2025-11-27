"use client"
import { useState } from "react"

export default function CommandCenter() {
  const [messages, setMessages] = useState<Array<{ role: string; text: string }>>([
    { role: "system", text: "AI Trading Assistant Active" },
    { role: "system", text: "Analyzing market conditions in real-time." },
  ])
  const [input, setInput] = useState("")
  const onSend = () => { if (!input.trim()) return; setMessages(m => [...m, { role: "user", text: input }]); setInput("") }
  return (
    <div className="rounded-xl border border-neutral-800 bg-neutral-900/60 p-4">
      <div className="text-sm font-medium">AI Command Center</div>
      <div className="mt-3 h-40 overflow-y-auto space-y-2">
        {messages.map((m, i) => (
          <div key={i} className={`text-xs ${m.role === "user" ? "text-neutral-200" : "text-neutral-400"}`}>{m.text}</div>
        ))}
      </div>
      <div className="mt-3 flex items-center gap-2">
        <input value={input} onChange={e => setInput(e.target.value)} placeholder="Ask anything..." className="flex-1 rounded-md bg-neutral-900 border border-neutral-800 px-3 py-2 text-xs" />
        <button onClick={onSend} className="rounded-md bg-white/10 hover:bg-white/20 border border-neutral-700 px-3 py-2 text-xs">Chat</button>
      </div>
    </div>
  )
}