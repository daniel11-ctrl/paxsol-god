import { create } from "zustand"
import { login, setAuth } from "../lib/api"

type AuthState = {
  token?: string
  setToken: (t?: string) => void
  signIn: (email: string, password: string) => Promise<boolean>
}

export const useAuth = create<AuthState>((set) => ({
  token: undefined,
  setToken: (t) => {
    set({ token: t })
    setAuth(t)
    if (t) localStorage.setItem("token", t)
    else localStorage.removeItem("token")
  },
  signIn: async (email, password) => {
    try {
      const { data } = await login(email, password)
      setAuth(data.access_token)
      set({ token: data.access_token })
      localStorage.setItem("token", data.access_token)
      return true
    } catch {
      return false
    }
  }
}))