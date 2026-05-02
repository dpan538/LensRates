export function ScoreCard({ label, value, sublabel, tone = "neutral" }: { label: string; value: string | number | null | undefined; sublabel?: string; tone?: "neutral" | "risk" | "good" }) {
  return (
    <div className={`score-card ${tone}`}>
      <span>{label}</span>
      <strong>{value ?? "n/a"}</strong>
      {sublabel ? <small>{sublabel}</small> : null}
    </div>
  );
}
