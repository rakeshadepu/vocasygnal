import type { LearningRoadmapResponse } from "../../types/learningRoadmap";
import ProgressBar from "../common/ProgressBar";
import { formatPercentage } from "../../utils/formatters";

interface RoadmapOverviewProps {
  roadmap: LearningRoadmapResponse;
}

export default function RoadmapOverview({ roadmap }: RoadmapOverviewProps) {
  return (
    <section
      className="overview-section"
      aria-labelledby="roadmap-overview-title"
    >
      <div className="section-heading">
        <div>
          <p className="eyebrow">YOUR LEARNING PLAN</p>
          <h2 id="roadmap-overview-title">Roadmap overview</h2>
        </div>
        <span className="updated-label">
          {roadmap.ready_goals} ready · {roadmap.blocked_goals} blocked
        </span>
      </div>

      <div className="stats-grid roadmap-stats">
        <article className="stat-card">
          <span className="stat-label">Total goals</span>
          <strong>{roadmap.total_goals}</strong>
          <span className="stat-detail">{roadmap.planned_goals} planned</span>
        </article>

        <article className="stat-card">
          <span className="stat-label">Completed</span>
          <strong>{roadmap.completed_goals}</strong>
          <span className="stat-detail">Goals achieved</span>
        </article>

        <article className="stat-card">
          <span className="stat-label">Remaining hours</span>
          <strong>{roadmap.remaining_estimated_hours}</strong>
          <span className="stat-detail">Estimated learning hours</span>
        </article>

        <article className="stat-card highlight-card">
          <span className="stat-label">Roadmap completion</span>
          <strong>{formatPercentage(roadmap.completion_percentage)}</strong>
          <ProgressBar
            value={roadmap.completion_percentage}
            label="Roadmap completion"
          />
        </article>
      </div>
    </section>
  );
}
