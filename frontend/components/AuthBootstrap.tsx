"use client"
import { useEffect } from "react"
import { useAuth } from "../store/auth"

export default function AuthBootstrap() {
  const { setToken } = useAuth()
  useEffect(() => {
    const t = typeof window !== "undefined" ? localStorage.getItem("token") || undefined : undefined
    if (t) setToken(t)
  }, [setToken])
  return null
}