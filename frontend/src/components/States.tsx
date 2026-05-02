export function LoadingState({ label = "正在加载数据" }: { label?: string }) {
  return <div className="state">{label}...</div>;
}

export function ErrorState({ message }: { message: string }) {
  return <div className="state error">数据加载失败：{message}</div>;
}

export function EmptyState({ label }: { label: string }) {
  return <div className="state">{label}</div>;
}
