import {
  APPLICATION_STATUSES,
  APPLICATION_STATUS_LABELS,
} from "../../../types/jobApplications";
import type { ApplicationInsights } from "../../../types/applicationInsights";

interface Props {
  insights: ApplicationInsights;
}

export default function ApplicationStatusDistribution({ insights }: Props) {
  const total = insights.total_applications;

  return (
    <section className="insights-panel">
      <div className="insights-panel-heading">
        <div>
          <h2>Application status</h2>
          <p>How your applications are distributed across each stage.</p>
        </div>
        <span className="insights-total">{total} total</span>
      </div>

      <div className="status-distribution">
        {APPLICATION_STATUSES.map((status) => {
          const count = insights.status_counts[status];
          const percentage = total > 0 ? (count / total) * 100 : 0;

          return (
            <div className="distribution-row" key={status}>
              <div className="distribution-label">
                <span className={`application-status status-${status}`}>
                  {APPLICATION_STATUS_LABELS[status]}
                </span>
                <strong>{count}</strong>
              </div>

              <div
                className="distribution-track"
                role="progressbar"
                aria-label={`${APPLICATION_STATUS_LABELS[status]} applications`}
                aria-valuemin={0}
                aria-valuemax={total || 1}
                aria-valuenow={count}
              >
                <span
                  className={`distribution-fill status-fill-${status}`}
                  style={{ width: `${percentage}%` }}
                />
              </div>

              <small>{percentage.toFixed(1)}%</small>
            </div>
          );
        })}
      </div>
    </section>
  );
}
