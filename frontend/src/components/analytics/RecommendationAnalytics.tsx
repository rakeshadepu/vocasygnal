import { useCallback, useEffect, useState } from "react";
import {
  getAllRecommendationFeedback,
  getRecommendationEvaluation,
  type AnalyticsFeedback,
  type AnalyticsFeedbackStatus,
  type RecommendationEvaluation,
} from "../../services/recommendationAnalyticsApi";
import "./RecommendationAnalytics.css";

interface RecommendationAnalyticsProps {
  candidateId: string;
}

interface AnalyticsData {
  evaluation: RecommendationEvaluation;
  feedback: AnalyticsFeedback[];
}

const FEEDBACK_LABELS: Record<AnalyticsFeedbackStatus, string> = {
  saved: "Saved",
  interested: "Interested",
  not_interested: "Not interested",
  applied: "Applied",
};

const FEEDBACK_ORDER: AnalyticsFeedbackStatus[] = [
  "saved",
  "interested",
  "applied",
  "not_interested",
];

const METRIC_DESCRIPTIONS = {
  precision:
    "The proportion of the top K recommendations that have positive feedback.",
  recall:
    "The proportion of all positively rated feedback records found in the top K recommendations.",
  ndcg: "Measures ranking quality. Relevant jobs appearing higher in the recommendation list receive more credit.",
};

function formatPercentage(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

function MetricCard({
  label,
  value,
  description,
}: {
  label: string;
  value: string;
  description: string;
}) {
  return (
    <article className="analytics-metric-card">
      <span className="analytics-metric-label">{label}</span>
      <strong className="analytics-metric-value">{value}</strong>
      <p>{description}</p>
    </article>
  );
}

function FeedbackDistribution({ feedback }: { feedback: AnalyticsFeedback[] }) {
  const counts = FEEDBACK_ORDER.reduce(
    (result, status) => {
      result[status] = feedback.filter((item) => item.status === status).length;
      return result;
    },
    {} as Record<AnalyticsFeedbackStatus, number>,
  );

  const maxCount = Math.max(...Object.values(counts), 1);

  return (
    <section
      className="analytics-panel"
      aria-labelledby="feedback-distribution-heading"
    >
      <div className="analytics-panel-heading">
        <div>
          <p className="analytics-eyebrow">FEEDBACK ACTIVITY</p>
          <h2 id="feedback-distribution-heading">Feedback distribution</h2>
        </div>
        <span className="analytics-count-pill">{feedback.length} total</span>
      </div>

      {feedback.length === 0 ? (
        <p className="analytics-empty">
          No recommendation feedback has been recorded yet. Your feedback
          activity will appear here.
        </p>
      ) : (
        <div className="feedback-distribution">
          {FEEDBACK_ORDER.map((status) => {
            const count = counts[status];
            const width = (count / maxCount) * 100;

            return (
              <div className="feedback-row" key={status}>
                <div className="feedback-row-heading">
                  <span>{FEEDBACK_LABELS[status]}</span>
                  <strong>{count}</strong>
                </div>

                <div
                  className="analytics-bar-track"
                  role="progressbar"
                  aria-label={`${FEEDBACK_LABELS[status]} feedback`}
                  aria-valuemin={0}
                  aria-valuemax={maxCount}
                  aria-valuenow={count}
                >
                  <div
                    className={`analytics-bar-fill ${status}`}
                    style={{ width: `${width}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}

function RecommendationAnalytics({
  candidateId,
}: RecommendationAnalyticsProps) {
  const [k, setK] = useState(10);
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [retryKey, setRetryKey] = useState(0);

  const loadAnalytics = useCallback(
    async (signal: AbortSignal) => {
      setLoading(true);
      setError("");

      try {
        const [evaluation, feedback] = await Promise.all([
          getRecommendationEvaluation(candidateId, k, signal),
          getAllRecommendationFeedback(candidateId, signal),
        ]);

        if (signal.aborted) return;

        setData({ evaluation, feedback });
      } catch (err) {
        if (signal.aborted) return;

        setError(
          err instanceof Error
            ? err.message
            : "Unable to load recommendation analytics.",
        );
        setData(null);
      } finally {
        if (!signal.aborted) {
          setLoading(false);
        }
      }
    },
    [candidateId, k],
  );

  useEffect(() => {
    const controller = new AbortController();

    const run = async () => {
      await loadAnalytics(controller.signal);
    };

    void run();

    return () => {
      controller.abort();
    };
  }, [loadAnalytics, retryKey]);

  const feedbackCount = data?.feedback.length ?? 0;

  const getFeedbackCount = (status: AnalyticsFeedbackStatus) =>
    data?.feedback.filter((item) => item.status === status).length ?? 0;

  const savedCount = getFeedbackCount("saved");
  const interestedCount = getFeedbackCount("interested");
  const appliedCount = getFeedbackCount("applied");
  const notInterestedCount = getFeedbackCount("not_interested");

  return (
    <section className="recommendation-analytics">
      <header className="analytics-page-header">
        <div>
          <p className="analytics-eyebrow">RECOMMENDATION INSIGHTS</p>
          <h2>Recommendation performance</h2>
          <p>
            Understand how your recommendation ranking performs and review the
            feedback you have provided.
          </p>
        </div>

        <label className="analytics-k-control">
          <span>Evaluate top</span>
          <select
            value={k}
            onChange={(event) => setK(Number(event.target.value))}
            aria-label="Number of recommendations to evaluate"
          >
            {[5, 10, 20, 50, 100].map((value) => (
              <option value={value} key={value}>
                {value} jobs
              </option>
            ))}
          </select>
        </label>
      </header>

      {loading && (
        <div className="analytics-state" role="status">
          Loading recommendation analytics...
        </div>
      )}

      {!loading && error && (
        <div className="analytics-state analytics-error" role="alert">
          <strong>Could not load recommendation analytics</strong>
          <span>{error}</span>
          <button
            type="button"
            onClick={() => setRetryKey((current) => current + 1)}
          >
            Try again
          </button>
        </div>
      )}

      {!loading && !error && data && (
        <>
          <section
            className="analytics-summary-grid"
            aria-label="Recommendation summary"
          >
            <article className="analytics-summary-card">
              <span>Recommendations evaluated</span>
              <strong>{data.evaluation.recommendations_evaluated}</strong>
              <small>Out of the selected top {data.evaluation.k}</small>
            </article>

            <article className="analytics-summary-card">
              <span>Relevant feedback records</span>
              <strong>{data.evaluation.relevant_feedback_count}</strong>
              <small>Saved and interested feedback</small>
            </article>

            <article className="analytics-summary-card">
              <span>Total feedback activity</span>
              <strong>{feedbackCount}</strong>
              <small>All recorded feedback statuses</small>
            </article>

            <article className="analytics-summary-card">
              <span>Jobs applied to</span>
              <strong>{appliedCount}</strong>
              <small>Recorded applied feedback</small>
            </article>
          </section>

          <section
            className="analytics-metrics-section"
            aria-labelledby="ranking-metrics-heading"
          >
            <div className="analytics-section-heading">
              <div>
                <p className="analytics-eyebrow">RANKING QUALITY</p>
                <h2 id="ranking-metrics-heading">Evaluation metrics</h2>
              </div>
              <span className="analytics-count-pill">
                Top {data.evaluation.k}
              </span>
            </div>

            <div className="analytics-metric-grid">
              <MetricCard
                label="Precision@K"
                value={formatPercentage(data.evaluation.precision_at_k)}
                description={METRIC_DESCRIPTIONS.precision}
              />

              <MetricCard
                label="Recall@K"
                value={formatPercentage(data.evaluation.recall_at_k)}
                description={METRIC_DESCRIPTIONS.recall}
              />

              <MetricCard
                label="NDCG@K"
                value={formatPercentage(data.evaluation.ndcg_at_k)}
                description={METRIC_DESCRIPTIONS.ndcg}
              />
            </div>
          </section>

          <section className="analytics-lower-grid">
            <FeedbackDistribution feedback={data.feedback} />

            <section
              className="analytics-panel analytics-activity-panel"
              aria-labelledby="activity-summary-heading"
            >
              <div className="analytics-panel-heading">
                <div>
                  <p className="analytics-eyebrow">YOUR ACTIVITY</p>
                  <h2 id="activity-summary-heading">Feedback overview</h2>
                </div>
              </div>

              <div className="analytics-activity-list">
                <div>
                  <span>Saved jobs</span>
                  <strong>{savedCount}</strong>
                </div>
                <div>
                  <span>Interested jobs</span>
                  <strong>{interestedCount}</strong>
                </div>
                <div>
                  <span>Applied jobs</span>
                  <strong>{appliedCount}</strong>
                </div>
                <div>
                  <span>Not interested</span>
                  <strong>{notInterestedCount}</strong>
                </div>
              </div>
            </section>
          </section>

          <p className="analytics-disclaimer">
            Evaluation uses your current recommendation ranking and recorded
            feedback. Saved jobs receive a higher relevance grade than
            interested jobs. These metrics are not historical performance
            trends.
          </p>
        </>
      )}
    </section>
  );
}

export default RecommendationAnalytics;
