"use client"
export default function CredentialHint({ setEmail, setPassword }: { setEmail: (v: string) => void; setPassword: (v: string) => void }) {
  const fill = () => { setEmail("test@example.com"); setPassword("test123456") }
  return (
    <div className="mt-3 text-xs text-neutral-400 flex items-center gap-2">
      <span>Sandbox credentials: test@example.com / test123456</span>
      <button onClick={fill} className="rounded bg-white/10 hover:bg-white/20 border border-neutral-700 px-2 py-1">Autofill</button>
    </div>
  )
}