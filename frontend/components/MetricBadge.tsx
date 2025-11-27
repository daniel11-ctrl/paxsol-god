export default function MetricBadge({ label, value, accent }: { label: string; value: string; accent?: "green" | "blue" | "neutral" }) {
  const color = accent === "green" ? "text-green-300" : accent === "blue" ? "text-blue-300" : "text-neutral-300"
  return (
    <div className="rounded-md border border-neutral-800 bg-neutral-900/60 px-3 py-2 text-sm transition-colors">
      <div className="text-neutral-400">{label}</div>
      <div className={`${color} font-medium transition-all duration-300`}>{value}</div>
    </div>
  )
}