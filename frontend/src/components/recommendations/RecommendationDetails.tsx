import type { RecommendationExplanation } from "../../types/recommendations";

interface RecommendationDetailsProps {
  explanation: RecommendationExplanation | null;
  loading: boolean;
  error: string;
}

function RecommendationDetails({
  explanation,
  loading,
  error,
}: RecommendationDetailsProps) {
  if (loading) {
    return (
      <div className="recommendation-details-state" role="status">
        Loading recommendation explanation...
      </div>
    );
  }

  if (error) {
    return (
      <div className="recommendation-details-error" role="alert">
        Could not load explanation: {error}
      </div>
    );
  }

  if (!explanation) return null;

  const { personalization } = explanation;

  return (
    <section
      className="recommendation-details"
      aria-label="Recommendation explanation"
    >
      <div className="recommendation-explanation-summary">
        <h4>Why this job matches you</h4>
        <p>{explanation.summary}</p>
      </div>

      <div className="recommendation-explanation-scores">
        <div>
          <span>Skill match</span>
          <strong>{Math.round(explanation.match_percentage)}%</strong>
        </div>
        <div>
          <span>Personalization</span>
          <strong>{Math.round(explanation.personalization_score)}%</strong>
        </div>
        <div>
          <span>Scoring method</span>
          <strong>{explanation.scoring_method}</strong>
        </div>
      </div>

      <div className="recommendation-breakdown">
        <h4>Skill score breakdown</h4>

        {explanation.skill_score_breakdown.length === 0 ? (
          <p className="recommendation-muted">
            No detailed skill breakdown is available.
          </p>
        ) : (
          <div className="recommendation-breakdown-list">
            {explanation.skill_score_breakdown.map((skill) => (
              <div
                className="recommendation-breakdown-item"
                key={skill.skill_name}
              >
                <div className="recommendation-breakdown-heading">
                  <strong>{skill.skill_name}</strong>
                  <span>
                    {Math.round(skill.contribution_percentage)}% contribution
                  </span>
                </div>

                <div
                  className="recommendation-progress-track"
                  role="progressbar"
                  aria-label={`${skill.skill_name} contribution`}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-valuenow={Math.min(
                    100,
                    Math.max(0, skill.contribution_percentage),
                  )}
                >
                  <span
                    style={{
                      width: `${Math.min(
                        100,
                        Math.max(0, skill.contribution_percentage),
                      )}%`,
                    }}
                  />
                </div>

                <div className="recommendation-breakdown-meta">
                  <span>{skill.matched ? "Matched" : "Missing"}</span>
                  {skill.proficiency && <span>{skill.proficiency}</span>}
                  {skill.years_experience !== null && (
                    <span>{skill.years_experience} years' experience</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="recommendation-personalization-details">
        <h4>Personalization details</h4>
        <p>
          Feedback status:{" "}
          <strong>
            {personalization.feedback_status ?? "No feedback yet"}
          </strong>
        </p>
        <p>
          Feedback boost: <strong>{personalization.feedback_boost}</strong>
        </p>
        {personalization.reason && <p>{personalization.reason}</p>}
        {personalization.excluded_from_recommendations && (
          <p className="recommendation-details-warning">
            This job is excluded: {personalization.exclusion_reason}
          </p>
        )}
      </div>
    </section>
  );
}

export default RecommendationDetails;
