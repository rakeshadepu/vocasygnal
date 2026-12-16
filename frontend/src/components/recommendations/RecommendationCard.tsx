import type {
  FeedbackStatus,
  JobRecommendationItem,
} from "../../types/recommendations";

interface RecommendationCardProps {
  recommendation: JobRecommendationItem;
  feedbackStatus?: FeedbackStatus;
  feedbackLoading: boolean;
  onFeedback: (jobId: string, status: FeedbackStatus) => void;
  onViewDetails: (jobId: string) => void;
  detailsOpen: boolean;
  children?: React.ReactNode;
}

const feedbackActions: {
  status: FeedbackStatus;
  label: string;
}[] = [
  { status: "interested", label: "Interested" },
  { status: "saved", label: "Save" },
  { status: "applied", label: "Applied" },
  { status: "not_interested", label: "Not interested" },
];

function RecommendationCard({
  recommendation,
  feedbackStatus,
  feedbackLoading,
  onFeedback,
  onViewDetails,
  detailsOpen,
  children,
}: RecommendationCardProps) {
  const { job } = recommendation;

  const postedDate = job.posted_at
    ? new Date(job.posted_at).toLocaleDateString()
    : null;

  return (
    <article className="recommendation-card">
      <div className="recommendation-card-header">
        <div className="recommendation-job-heading">
          <h3>{job.title}</h3>
          <p>
            {job.location || "Location not specified"}
            {job.employment_type ? ` · ${job.employment_type}` : ""}
          </p>
          {postedDate && (
            <span className="recommendation-posted-date">
              Posted {postedDate}
            </span>
          )}
        </div>

        <div
          className="recommendation-match-score"
          aria-label={`${Math.round(recommendation.match_percentage)} percent skill match`}
        >
          <strong>{Math.round(recommendation.match_percentage)}%</strong>
          <span>Match</span>
        </div>
      </div>

      <div className="recommendation-personalization">
        <span>
          Personalization score:{" "}
          <strong>{Math.round(recommendation.personalization_score)}%</strong>
        </span>
        {recommendation.personalization_reason && (
          <p>{recommendation.personalization_reason}</p>
        )}
      </div>

      <p className="recommendation-description">{job.description}</p>

      <div className="recommendation-skills">
        <div>
          <h4>Matched skills</h4>
          <div className="recommendation-skill-list">
            {recommendation.matched_skills.length > 0 ? (
              recommendation.matched_skills.map((skill) => (
                <span className="skill-chip matched" key={skill}>
                  {skill}
                </span>
              ))
            ) : (
              <span className="recommendation-muted">No matched skills</span>
            )}
          </div>
        </div>

        <div>
          <h4>Skills to develop</h4>
          <div className="recommendation-skill-list">
            {recommendation.missing_skills.length > 0 ? (
              recommendation.missing_skills.map((skill) => (
                <span className="skill-chip missing" key={skill}>
                  {skill}
                </span>
              ))
            ) : (
              <span className="recommendation-muted">
                No missing skills identified
              </span>
            )}
          </div>
        </div>
      </div>

      <div className="recommendation-card-actions">
        <button
          type="button"
          className="recommendation-details-button"
          onClick={() => onViewDetails(job.id)}
          aria-expanded={detailsOpen}
        >
          {detailsOpen ? "Hide explanation" : "View explanation"}
        </button>

        {job.source_url && (
          <a
            href={job.source_url}
            target="_blank"
            rel="noopener noreferrer"
            className="recommendation-source-link"
          >
            View original job
          </a>
        )}
      </div>

      {detailsOpen && children}

      <div className="recommendation-feedback">
        <span className="recommendation-feedback-label">
          Your feedback
          {feedbackStatus && (
            <strong> · {feedbackStatus.replace("_", " ")}</strong>
          )}
        </span>

        <div className="recommendation-feedback-actions">
          {feedbackActions.map((action) => (
            <button
              type="button"
              key={action.status}
              className={
                feedbackStatus === action.status
                  ? "recommendation-feedback-active"
                  : ""
              }
              disabled={feedbackLoading}
              aria-pressed={feedbackStatus === action.status}
              onClick={() => onFeedback(job.id, action.status)}
            >
              {action.label}
            </button>
          ))}
        </div>
      </div>
    </article>
  );
}

export default RecommendationCard;
