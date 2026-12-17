import { useEffect, useState } from "react";
import { getApplicationStatusHistory } from "../../../services/applicationInsightsApi";
import { APPLICATION_STATUS_LABELS } from "../../../types/jobApplications";
import type { ApplicationStatusHistory } from "../../../types/applicationInsights";
import type { ApplicationStatus } from "../../../types/jobApplications";

interface Props {
  candidateId: string;
  applicationId: string;
  applicationTitle: string;
}

function formatTimestamp(value: string): string {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export default function ApplicationTimeline({
  candidateId,
  applicationId,
  applicationTitle,
}: Props) {
  const [history, setHistory] = useState<ApplicationStatusHistory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();

    async function loadHistory() {
      setLoading(true);
      setError("");

      try {
        const result = await getApplicationStatusHistory(
          candidateId,
          applicationId,
          controller.signal,
        );

        if (!controller.signal.aborted) {
          setHistory(result.items);
        }
      } catch (err) {
        if (controller.signal.aborted) return;

        setError(
          err instanceof Error
            ? err.message
            : "Could not load application history.",
        );
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }

    void loadHistory();

    return () => controller.abort();
  }, [candidateId, applicationId]);

  return (
    <section className="insights-panel timeline-panel">
      <div className="insights-panel-heading">
        <div>
          <h2>Status timeline</h2>
          <p>{applicationTitle}</p>
        </div>
      </div>

      {loading ? (
        <div className="application-state" role="status">
          Loading status history...
        </div>
      ) : error ? (
        <div className="application-error" role="alert">
          {error}
        </div>
      ) : history.length === 0 ? (
        <div className="application-empty">
          <h3>No status history available</h3>
          <p>Status changes will appear here as they are recorded.</p>
        </div>
      ) : (
        <ol className="application-timeline">
          {history.map((event) => (
            <li className="timeline-event" key={event.id}>
              <span className="timeline-marker" aria-hidden="true" />
              <div className="timeline-event-content">
                <strong>
                  {event.previous_status
                    ? `${APPLICATION_STATUS_LABELS[event.previous_status]} → ${APPLICATION_STATUS_LABELS[event.new_status]}`
                    : `Application created: ${APPLICATION_STATUS_LABELS[event.new_status]}`}
                </strong>
                <time dateTime={event.created_at}>
                  {formatTimestamp(event.created_at)}
                </time>
                <span
                  className={`application-status status-${event.new_status as ApplicationStatus}`}
                >
                  {APPLICATION_STATUS_LABELS[event.new_status]}
                </span>
              </div>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
