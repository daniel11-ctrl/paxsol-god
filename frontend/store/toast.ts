import { create } from "zustand"

export type ToastItem = { id: string; message: string; type?: "info" | "error" | "success" }
type ToastState = { items: ToastItem[]; push: (message: string, type?: ToastItem["type"]) => void; remove: (id: string) => void }

export const useToast = create<ToastState>((set) => ({
  items: [],
  push: (message, type = "info") => set((s) => ({ items: [...s.items, { id: crypto.randomUUID(), message, type }] })),
  remove: (id) => set((s) => ({ items: s.items.filter((t) => t.id !== id) }))
}))