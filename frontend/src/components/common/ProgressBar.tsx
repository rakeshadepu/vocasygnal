interface ProgressBarProps {
  value: number;
  color?: "purple" | "green" | "blue";
  label?: string;
}

export default function ProgressBar({
  value,
  color = "purple",
  label = "Progress",
}: ProgressBarProps) {
  const percentage = Number.isFinite(value)
    ? Math.min(100, Math.max(0, value))
    : 0;

  return (
    <div
      className="progress-track"
      role="progressbar"
      aria-label={label}
      aria-valuenow={Math.round(percentage)}
      aria-valuemin={0}
      aria-valuemax={100}
    >
      <div
        className={`progress-fill ${color}`}
        style={{ width: `${percentage}%` }}
      />
    </div>
  );
}
