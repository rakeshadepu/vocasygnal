import type {
  LearningHours,
  LearningMilestoneAnalytics,
  LearningMilestoneHours,
} from "../../types/learningProgress";
import ProgressBar from "../common/ProgressBar";
import { formatPercentage } from "../../utils/formatters";

interface LearningAnalyticsProps {
  hours: LearningHours;
  milestones: LearningMilestoneAnalytics;
  milestoneHours: LearningMilestoneHours;
}

export default function LearningAnalytics({
  hours,
  milestones,
  milestoneHours,
}: LearningAnalyticsProps) {
  const hoursPercentage =
    hours.total_estimated_hours > 0
      ? (hours.completed_hours / hours.total_estimated_hours) * 100
      : 0;

  const remainingMilestones = Math.max(
    0,
    milestones.total_milestones - milestones.completed_milestones,
  );

  return (
    <section className="analytics-grid">
      <article className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">TIME INVESTMENT</p>
            <h2>Learning hours</h2>
          </div>
          <span className="panel-icon">◷</span>
        </div>

        <div className="hours-total">
          <strong>{hours.completed_hours}</strong>
          <span>of {hours.total_estimated_hours} hours completed</span>
        </div>

        <ProgressBar value={hoursPercentage} color="blue" />

        <div className="metric-row">
          <span>Remaining</span>
          <strong>{hours.remaining_hours} hrs</strong>
        </div>
      </article>

      <article className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">MILESTONE TRACKER</p>
            <h2>Milestone progress</h2>
          </div>
          <span className="panel-icon">◎</span>
        </div>

        <div className="hours-total">
          <strong>{formatPercentage(milestones.completion_percentage)}</strong>
          <span>overall completion</span>
        </div>

        <ProgressBar value={milestones.completion_percentage} color="green" />

        <div className="metric-row">
          <span>
            {milestones.completed_milestones} of {milestones.total_milestones}{" "}
            completed
          </span>
          <strong>{remainingMilestones} left</strong>
        </div>

        <div className="metric-row secondary-metric">
          <span>Milestone hours completed</span>
          <strong>
            {milestoneHours.completed_hours} /{" "}
            {milestoneHours.total_estimated_hours} hrs
          </strong>
        </div>
      </article>
    </section>
  );
}
