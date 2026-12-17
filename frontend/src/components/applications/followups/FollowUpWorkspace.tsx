
import { useEffect, useState } from "react";
import { getApplicationFollowUps } from "../../../services/applicationInsightsApi";
import { updateApplication } from "../../../services/jobApplicationsApi";
import { APPLICATION_STATUS_LABELS } from "../../../types/jobApplications";
import type { FollowUpKind } from "../../../types/applicationInsights";
import type { JobApplication } from "../../../types/jobApplications";

interface Props {
  candidateId: string;
  onSelectApplication: (application: JobApplication) => void;
}

function formatDate(value: string | null): string {
  if (!value) return "Not set";

  return new Intl.DateTimeFormat(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(new Date(`${value}T00:00:00`));
}

export default function FollowUpWorkspace({
  candidateId,
  onSelectApplication,
}: Props) {
  const [kind, setKind] = useState<FollowUpKind>("upcoming");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [page, setPage] = useState(1);
  const [items, setItems] = useState<JobApplication[]>([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(0);
  const [loading, setLoading] = useState(true);
  const [updatingId, setUpdatingId] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function loadFollowUps() {
      try {
        const result = await getApplicationFollowUps(
          candidateId,
          {
            kind,
            start_date: startDate || undefined,
            end_date: endDate || undefined,
            page,
            page_size: 10,
          },
          controller.signal,
        );

        if (controller.signal.aborted) return;

        setItems(result.items);
        setTotal(result.total);
        setTotalPages(result.total_pages);
        setError("");
      } catch (err) {
        if (controller.signal.aborted) return;

        setError(
          err instanceof Error
            ? err.message
            : "Could not load follow-ups.",
        );
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    void loadFollowUps();

    return () => controller.abort();
  }, [candidateId, kind, startDate, endDate, page, reloadKey]);

  function handleKindChange(nextKind: FollowUpKind) {
    setLoading(true);
    setKind(nextKind);
    setPage(1);
  }

  function handleStartDateChange(value: string) {
    setLoading(true);
    setStartDate(value);
    setPage(1);
  }

  function handleEndDateChange(value: string) {
    setLoading(true);
    setEndDate(value);
    setPage(1);
  }

  function handlePageChange(nextPage: number) {
    setLoading(true);
    setPage(nextPage);
  }

  function handleRetry() {
    setLoading(true);
    setReloadKey((current) => current + 1);
  }

  function handleClearDates() {
    setLoading(true);
    setStartDate("");
    setEndDate("");
    setPage(1);
  }

  async function clearFollowUp(application: JobApplication) {
    setUpdatingId(application.id);
    setError("");

    try {
      await updateApplication(candidateId, application.id, {
        follow_up_date: null,
      });

      setLoading(true);
      setReloadKey((current) => current + 1);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Could not update the follow-up.",
      );
    } finally {
      setUpdatingId(null);
    }
  }

  return (
    <section className="insights-panel follow-up-panel">
      <div className="insights-panel-heading">
        <div>
          <h2>Follow-up workspace</h2>
          <p>Keep track of applications that need your attention.</p>
        </div>
        <span className="insights-total">{total} found</span>
      </div>

      <div className="follow-up-controls">
        <label>
          Follow-up type
          <select
            value={kind}
            onChange={(event) =>
              handleKindChange(event.target.value as FollowUpKind)
            }
          >
            <option value="overdue">Overdue</option>
            <option value="upcoming">Upcoming</option>
            <option value="all">All follow-ups</option>
          </select>
        </label>

        <label>
          From
          <input
            type="date"
            value={startDate}
            onChange={(event) =>
              handleStartDateChange(event.target.value)
            }
          />
        </label>

        <label>
          To
          <input
            type="date"
            value={endDate}
            onChange={(event) =>
              handleEndDateChange(event.target.value)
            }
          />
        </label>

        <button
          type="button"
          className="application-secondary-button"
          onClick={handleClearDates}
        >
          Clear dates
        </button>
      </div>

      {error && (
        <div className="application-error" role="alert">
          <span>{error}</span>
          <button type="button" onClick={handleRetry}>
            Retry
          </button>
        </div>
      )}

      {loading ? (
        <div className="application-state" role="status">
          Loading follow-ups...
        </div>
      ) : items.length === 0 ? (
        <div className="application-empty">
          <h3>No follow-ups found</h3>
          <p>
            There are no applications matching this follow-up filter.
          </p>
        </div>
      ) : (
        <div className="follow-up-list">
          {items.map((application) => (
            <article className="follow-up-item" key={application.id}>
              <div className="follow-up-main">
                <h3>{application.job.title}</h3>
                <p>{application.job.company.name}</p>

                <div className="follow-up-meta">
                  <span>
                    Due {formatDate(application.follow_up_date)}
                  </span>
                  <span
                    className={`application-status status-${application.status}`}
                  >
                    {APPLICATION_STATUS_LABELS[application.status]}
                  </span>
                </div>
              </div>

              <div className="follow-up-actions">
                <button
                  type="button"
                  className="application-secondary-button"
                  onClick={() => onSelectApplication(application)}
                >
                  View timeline
                </button>

                <button
                  type="button"
                  className="application-secondary-button"
                  disabled={updatingId === application.id}
                  onClick={() => void clearFollowUp(application)}
                >
                  {updatingId === application.id
                    ? "Updating..."
                    : "Clear follow-up"}
                </button>
              </div>
            </article>
          ))}
        </div>
      )}

      {!loading && totalPages > 1 && (
        <div className="application-pagination">
          <button
            type="button"
            disabled={page <= 1}
            onClick={() => handlePageChange(page - 1)}
          >
            Previous
          </button>

          <span>
            Page {page} of {totalPages}
          </span>

          <button
            type="button"
            disabled={page >= totalPages}
            onClick={() => handlePageChange(page + 1)}
          >
            Next
          </button>
        </div>
      )}
    </section>
  );
}
