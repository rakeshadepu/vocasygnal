import type { LearningOverview as LearningOverviewData } from "../../types/learningProgress";
import ProgressBar from "../common/ProgressBar";
import { formatPercentage } from "../../utils/formatters";

interface DashboardOverviewProps {
  overview: LearningOverviewData;
}

export default function DashboardOverview({
  overview,
}: DashboardOverviewProps) {
  return (
    <section className="overview-section">
      <div className="section-heading">
        <div>
          <p className="eyebrow">AT A GLANCE</p>
          <h2>Learning overview</h2>
        </div>
        <span className="updated-label">Live data from your profile</span>
      </div>

      <div className="stats-grid">
        <article className="stat-card">
          <span className="stat-label">Total goals</span>
          <strong>{overview.total_goals}</strong>
          <span className="stat-detail">{overview.planned_goals} planned</span>
        </article>

        <article className="stat-card">
          <span className="stat-label">Completed goals</span>
          <strong>{overview.completed_goals}</strong>
          <span className="stat-detail">Goals achieved</span>
        </article>

        <article className="stat-card">
          <span className="stat-label">In progress</span>
          <strong>{overview.in_progress_goals}</strong>
          <span className="stat-detail">Currently active</span>
        </article>

        <article className="stat-card highlight-card">
          <span className="stat-label">Overall completion</span>
          <strong>{formatPercentage(overview.completion_percentage)}</strong>
          <ProgressBar value={overview.completion_percentage} />
        </article>
      </div>
    </section>
  );
}
