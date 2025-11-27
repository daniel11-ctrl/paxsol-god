"use client"
import { useToast } from "../store/toast"
import { useEffect } from "react"

export default function Toast() {
  const { items, remove } = useToast()
  useEffect(() => {
    const timers = items.map((t) => setTimeout(() => remove(t.id), 3000))
    return () => timers.forEach(clearTimeout)
  }, [items, remove])
  return (
    <div className="fixed bottom-4 right-4 space-y-2 z-50">
      {items.map((t) => (
        <div key={t.id} className={`rounded-md px-3 py-2 text-sm border ${t.type === "error" ? "bg-red-500/15 text-red-300 border-red-500/30" : t.type === "success" ? "bg-green-500/15 text-green-300 border-green-500/30" : "bg-neutral-800 text-neutral-200 border-neutral-700"}`}>{t.message}</div>
      ))}
    </div>
  )
}