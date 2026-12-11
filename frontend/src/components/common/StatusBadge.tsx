import type { LearningStatus } from "../../types/learningProgress";

interface StatusBadgeProps {
  status: LearningStatus;
}

export default function StatusBadge({ status }: StatusBadgeProps) {
  const label = status.replace("_", " ");

  return <span className={`status ${status}`}>{label}</span>;
}
