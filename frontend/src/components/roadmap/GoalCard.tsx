import type { LearningGoal, LearningStatus } from "../../types/learningRoadmap";
import ProgressBar from "../common/ProgressBar";
import StatusBadge from "../common/StatusBadge";

interface GoalCardProps {
  goal: LearningGoal;
  updating: boolean;
  onStatusChange: (goalId: string, status: LearningStatus) => void;
  onManage: (goal: LearningGoal) => void;
}

const statuses: LearningStatus[] = ["planned", "in_progress", "completed"];

export default function GoalCard({
  goal,
  updating,
  onStatusChange,
  onManage,
}: GoalCardProps) {
  const canComplete = goal.total_milestones === goal.completed_milestones;

  return (
    <article className="panel roadmap-goal-card">
      <div className="roadmap-goal-heading">
        <div>
          <p className="eyebrow">
            {goal.stage} · {goal.priority} priority
          </p>
          <h3>{goal.skill_name}</h3>
        </div>
        <StatusBadge status={goal.status} />
      </div>

      <div className="roadmap-goal-meta">
        <span>{goal.estimated_hours} estimated hours</span>
        <span>{goal.jobs_requiring_skill} jobs require this skill</span>
        <span>{goal.demand_percentage.toFixed(1)}% demand</span>
      </div>

      <div className="roadmap-goal-progress">
        <div className="metric-row">
          <span>Milestone progress</span>
          <strong>
            {goal.completed_milestones}/{goal.total_milestones} completed
          </strong>
        </div>
        <ProgressBar
          value={goal.milestone_completion_percentage}
          label={`${goal.skill_name} milestone progress`}
        />
      </div>

      {goal.is_blocked && (
        <div className="roadmap-notice" role="status">
          <strong>Prerequisites needed</strong>
          <span>
            {goal.missing_prerequisites.join(", ") ||
              "Complete the required prerequisite skills first."}
          </span>
        </div>
      )}

      {!goal.is_blocked && goal.prerequisites.length > 0 && (
        <p className="roadmap-prerequisites">
          Prerequisites: {goal.prerequisites.join(", ")}
        </p>
      )}

      <div className="roadmap-goal-actions">
        <label>
          <span className="sr-only">Status for {goal.skill_name}</span>
          <select
            value={goal.status}
            disabled={
              updating || (goal.is_blocked && goal.status !== "planned")
            }
            onChange={(event) =>
              onStatusChange(goal.id, event.target.value as LearningStatus)
            }
          >
            {statuses.map((status) => (
              <option
                key={status}
                value={status}
                disabled={
                  status === "completed" && (!canComplete || goal.is_blocked)
                }
              >
                {status.replace("_", " ")}
              </option>
            ))}
          </select>
        </label>

        <button type="button" onClick={() => onManage(goal)}>
          Manage milestones & resources
        </button>
      </div>

      {!canComplete && goal.status !== "completed" && (
        <p className="roadmap-hint">
          Complete all milestones before marking this goal as completed.
        </p>
      )}
    </article>
  );
}
