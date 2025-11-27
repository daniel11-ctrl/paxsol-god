"use client"
import { useState } from "react"

export default function Collapsible({ title, children, defaultOpen = false }: { title: string; children: React.ReactNode; defaultOpen?: boolean }) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div className="rounded-lg border border-neutral-800">
      <button onClick={() => setOpen((v) => !v)} className="w-full flex items-center justify-between px-3 py-2 text-sm bg-neutral-900">
        <span className="text-neutral-300">{title}</span>
        <span className="text-neutral-500">{open ? "−" : "+"}</span>
      </button>
      {open && <div className="px-3 py-3 text-sm text-neutral-300">{children}</div>}
    </div>
  )
}