import { useCallback, useEffect, useMemo, useState } from "react";
import {
  deleteRecommendationFeedback,
  getRecommendationFeedback,
  setRecommendationFeedback,
} from "../../services/recommendationsApi";
import { getCompany, getJob } from "../../services/jobsApi";
import type { CompanyDetails, JobDetails } from "../../types/jobs";
import type { RecommendationFeedback } from "../../types/recommendations";
import "./savedJobs.css";

interface SavedJob {
  feedback: RecommendationFeedback;
  job: JobDetails;
  companyName: string;
}

interface SavedJobsProps {
  candidateId: string;
}

interface ComparisonField {
  label: string;
  value: (savedJob: SavedJob) => string;
}

const FEEDBACK_PAGE_SIZE = 100;
const SAVED_JOBS_PAGE_SIZE = 10;
const MAX_COMPARISON_JOBS = 3;

const comparisonFields: ComparisonField[] = [
  { label: "Company", value: (item) => item.companyName },
  { label: "Location", value: (item) => item.job.location || "Not specified" },
  {
    label: "Employment type",
    value: (item) => item.job.employment_type || "Not specified",
  },
  {
    label: "Posted date",
    value: (item) =>
      item.job.posted_at
        ? new Date(item.job.posted_at).toLocaleDateString()
        : "Not specified",
  },
  {
    label: "Description",
    value: (item) => item.job.description || "Not provided",
  },
  { label: "Source", value: (item) => item.job.source || "Not specified" },
  {
    label: "Original listing",
    value: (item) => item.job.source_url || "Not available",
  },
];

export function SavedJobs({ candidateId }: SavedJobsProps) {
  const [savedJobs, setSavedJobs] = useState<SavedJob[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [pendingJobId, setPendingJobId] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [confirmingJobId, setConfirmingJobId] = useState<string | null>(null);
  const [selectedJobIds, setSelectedJobIds] = useState<string[]>([]);
  const [showComparison, setShowComparison] = useState(false);
  const [selectionMessage, setSelectionMessage] = useState<string | null>(null);

  const loadSavedJobs = useCallback(
    async (signal: AbortSignal) => {
      try {
        const firstPage = await getRecommendationFeedback(
          candidateId,
          1,
          FEEDBACK_PAGE_SIZE,
          signal,
        );

        const feedbackItems = [...firstPage.items];

        for (
          let currentPage = 2;
          currentPage <= Math.ceil(firstPage.total / FEEDBACK_PAGE_SIZE);
          currentPage += 1
        ) {
          const response = await getRecommendationFeedback(
            candidateId,
            currentPage,
            FEEDBACK_PAGE_SIZE,
            signal,
          );
          feedbackItems.push(...response.items);
        }

        const savedFeedback = feedbackItems.filter(
          (item) => item.status === "saved",
        );

        const companyCache = new Map<string, Promise<CompanyDetails>>();

        const jobs = await Promise.all(
          savedFeedback.map(async (feedback) => {
            try {
              const job = await getJob(feedback.job_id, signal);

              if (!companyCache.has(job.company_id)) {
                companyCache.set(
                  job.company_id,
                  getCompany(job.company_id, signal),
                );
              }

              let companyName = "Company unavailable";

              try {
                const company = await companyCache.get(job.company_id);
                companyName = company?.name ?? companyName;
              } catch {
                // Keep the fallback company name.
              }

              return { feedback, job, companyName };
            } catch {
              // Skip jobs that are no longer available.
              return null;
            }
          }),
        );

        if (!signal.aborted) {
          const availableJobs = jobs.filter(
            (item): item is SavedJob => item !== null,
          );

          setSavedJobs(
            availableJobs.sort(
              (a, b) =>
                new Date(b.feedback.updated_at).getTime() -
                new Date(a.feedback.updated_at).getTime(),
            ),
          );

          setSelectedJobIds((current) =>
            current.filter((id) =>
              availableJobs.some((item) => item.job.id === id),
            ),
          );
          setPage(1);
        }
      } catch (loadError) {
        if (!signal.aborted) {
          setError(
            loadError instanceof Error
              ? loadError.message
              : "Unable to load saved jobs.",
          );
        }
      } finally {
        if (!signal.aborted) {
          setLoading(false);
        }
      }
    },
    [candidateId],
  );

  useEffect(() => {
    const controller = new AbortController();

    // eslint-disable-next-line react-hooks/set-state-in-effect
    void loadSavedJobs(controller.signal);

    return () => controller.abort();
  }, [loadSavedJobs]);

  const totalPages = Math.max(
    1,
    Math.ceil(savedJobs.length / SAVED_JOBS_PAGE_SIZE),
  );

  const visibleJobs = useMemo(() => {
    const start = (page - 1) * SAVED_JOBS_PAGE_SIZE;
    return savedJobs.slice(start, start + SAVED_JOBS_PAGE_SIZE);
  }, [savedJobs, page]);

  const comparisonJobs = useMemo(
    () =>
      selectedJobIds
        .map((id) => savedJobs.find((item) => item.job.id === id))
        .filter((item): item is SavedJob => item !== undefined),
    [savedJobs, selectedJobIds],
  );


  const toggleComparisonSelection = (jobId: string) => {
    setSelectionMessage(null);

    if (selectedJobIds.includes(jobId)) {
      const updated = selectedJobIds.filter((id) => id !== jobId);
      setSelectedJobIds(updated);

      if (updated.length < 2) {
        setShowComparison(false);
      }

      return;
    }

    if (selectedJobIds.length >= MAX_COMPARISON_JOBS) {
      setSelectionMessage("You can compare up to 3 jobs at a time.");
      return;
    }

    setSelectedJobIds((current) => [...current, jobId]);
  };

  const removeFromComparison = (jobId: string) => {
    const updated = selectedJobIds.filter((id) => id !== jobId);
    setSelectedJobIds(updated);

  if (updated.length < 2) {
    setShowComparison(false);
  }
};


  const handleStatusChange = async (
    jobId: string,
    status: "interested" | "applied",
  ) => {
    setPendingJobId(jobId);
    setActionError(null);

    try {
      await setRecommendationFeedback(candidateId, jobId, status);

      setSavedJobs((current) =>
        current.filter((item) => item.job.id !== jobId),
      );
      setSelectedJobIds((current) => current.filter((id) => id !== jobId));
      setConfirmingJobId(null);
    } catch (actionFailure) {
      setActionError(
        actionFailure instanceof Error
          ? actionFailure.message
          : "Unable to update job status.",
      );
    } finally {
      setPendingJobId(null);
    }
  };

  const handleRemove = async (jobId: string) => {
    setPendingJobId(jobId);
    setActionError(null);

    try {
      await deleteRecommendationFeedback(candidateId, jobId);

      setSavedJobs((current) =>
        current.filter((item) => item.job.id !== jobId),
      );
      setSelectedJobIds((current) => current.filter((id) => id !== jobId));
      setConfirmingJobId(null);
    } catch (actionFailure) {
      setActionError(
        actionFailure instanceof Error
          ? actionFailure.message
          : "Unable to remove saved job.",
      );
    } finally {
      setPendingJobId(null);
    }
  };

  if (loading) {
    return (
      <section className="saved-jobs" aria-live="polite">
        <p className="saved-jobs__status">Loading saved jobs...</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="saved-jobs" aria-labelledby="saved-jobs-title">
        <h2 id="saved-jobs-title">Saved jobs</h2>
        <p className="saved-jobs__error" role="alert">
          {error}
        </p>
        <button
          type="button"
          className="saved-jobs__button saved-jobs__button--primary"
          onClick={() => {
            setLoading(true);
            setError(null);
            setActionError(null);
            const controller = new AbortController();
            void loadSavedJobs(controller.signal);
          }}
        >
          Try again
        </button>
      </section>
    );
  }

  return (
    <section className="saved-jobs" aria-labelledby="saved-jobs-title">
      <header className="saved-jobs__header">
        <div>
          <h2 id="saved-jobs-title">Saved jobs</h2>
          <p>Keep track of opportunities you want to revisit.</p>
        </div>
        <span className="saved-jobs__count">
          {savedJobs.length} {savedJobs.length === 1 ? "job" : "jobs"}
        </span>
      </header>

      {actionError && (
        <p className="saved-jobs__error" role="alert">
          {actionError}
        </p>
      )}

      {savedJobs.length === 0 ? (
        <div className="saved-jobs__empty">
          <h3>No saved jobs yet</h3>
          <p>
            Save interesting opportunities from your recommendations to find
            them here.
          </p>
        </div>
      ) : (
        <>
          <section
            className="saved-jobs__comparison-toolbar"
            aria-label="Job comparison controls"
          >
            <div>
              <h3>Compare opportunities</h3>
              <p>
                Select 2 or 3 jobs to review their differences side by side.
              </p>
            </div>

            <div className="saved-jobs__comparison-actions">
              <span aria-live="polite">
                {selectedJobIds.length} / {MAX_COMPARISON_JOBS} selected
              </span>
              <button
                type="button"
                disabled={selectedJobIds.length === 0}
                onClick={() => {
                  setSelectedJobIds([]);
                  setShowComparison(false);
                  setSelectionMessage(null);
                }}
              >
                Clear selection
              </button>
              <button
                type="button"
                className="saved-jobs__compare-button"
                disabled={selectedJobIds.length < 2}
                onClick={() => setShowComparison(true)}
              >
                Compare jobs
              </button>
            </div>

            {selectionMessage && (
              <p className="saved-jobs__selection-message" role="alert">
                {selectionMessage}
              </p>
            )}
          </section>

          {showComparison && comparisonJobs.length >= 2 && (
            <section
              className="job-comparison"
              aria-labelledby="job-comparison-title"
            >
              <header className="job-comparison__header">
                <div>
                  <h3 id="job-comparison-title">Job comparison</h3>
                  <p>
                    Differences are highlighted to help you evaluate each
                    opportunity.
                  </p>
                </div>
                <button type="button" onClick={() => setShowComparison(false)}>
                  Close comparison
                </button>
              </header>

              <div
                className="job-comparison__scroll"
                role="region"
                aria-label="Side-by-side job comparison"
                tabIndex={0}
              >
                <table className="job-comparison__table">
                  <thead>
                    <tr>
                      <th scope="col">Details</th>
                      {comparisonJobs.map((item) => (
                        <th scope="col" key={item.job.id}>
                          <div className="job-comparison__job-heading">
                            <strong>{item.job.title}</strong>
                            <span>{item.companyName}</span>
                            <button
                              type="button"
                              onClick={() => removeFromComparison(item.job.id)}
                              aria-label={`Remove ${item.job.title} from comparison`}
                            >
                              Remove
                            </button>
                          </div>
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {comparisonFields.map((field) => {
                      const values = comparisonJobs.map(field.value);
                      const hasDifference = new Set(values).size > 1;

                      return (
                        <tr
                          key={field.label}
                          className={
                            hasDifference
                              ? "job-comparison__row--different"
                              : undefined
                          }
                        >
                          <th scope="row">{field.label}</th>
                          {comparisonJobs.map((item) => {
                            const value = field.value(item);

                            return (
                              <td
                                key={item.job.id}
                                className={
                                  hasDifference
                                    ? "job-comparison__cell--different"
                                    : undefined
                                }
                              >
                                {field.label === "Original listing" &&
                                item.job.source_url ? (
                                  <a
                                    href={item.job.source_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                  >
                                    Open original listing ↗
                                  </a>
                                ) : (
                                  value
                                )}
                              </td>
                            );
                          })}
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              <p className="job-comparison__legend">
                Highlighted rows contain differences between the selected jobs.
              </p>
            </section>
          )}

          <div className="saved-jobs__list">
            {visibleJobs.map(({ feedback, job, companyName }) => {
              const isPending = pendingJobId === job.id;
              const isConfirming = confirmingJobId === job.id;
              const isSelected = selectedJobIds.includes(job.id);

              return (
                <article
                  className={`saved-job-card${isSelected ? " saved-job-card--selected" : ""}`}
                  key={job.id}
                >
                  <div className="saved-job-card__content">
                    <div className="saved-job-card__heading">
                      <div>
                        <h3>{job.title}</h3>
                        <p className="saved-job-card__company">{companyName}</p>
                      </div>
                      <span className="saved-job-card__date">
                        Saved{" "}
                        {new Date(feedback.updated_at).toLocaleDateString()}
                      </span>
                    </div>

                    <div className="saved-job-card__metadata">
                      {job.location && <span>{job.location}</span>}
                      {job.employment_type && (
                        <span>{job.employment_type}</span>
                      )}
                    </div>

                    {job.source_url && (
                      <a
                        className="saved-job-card__link"
                        href={job.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        View original job <span aria-hidden="true">↗</span>
                      </a>
                    )}
                  </div>

                  <label className="saved-job-card__compare">
                    <input
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => toggleComparisonSelection(job.id)}
                      aria-label={`Select ${job.title} for comparison`}
                    />
                    <span>Add to comparison</span>
                  </label>

                  <div className="saved-job-card__actions">
                    <button
                      type="button"
                      disabled={isPending}
                      onClick={() =>
                        void handleStatusChange(job.id, "interested")
                      }
                    >
                      {isPending ? "Updating..." : "Mark interested"}
                    </button>
                    <button
                      type="button"
                      disabled={isPending}
                      onClick={() => void handleStatusChange(job.id, "applied")}
                    >
                      Mark applied
                    </button>
                    <button
                      type="button"
                      className="saved-job-card__remove"
                      disabled={isPending}
                      onClick={() =>
                        setConfirmingJobId(isConfirming ? null : job.id)
                      }
                    >
                      Remove
                    </button>
                  </div>

                  {isConfirming && (
                    <div className="saved-job-card__confirmation">
                      <p>Remove this job from your saved list?</p>
                      <button
                        type="button"
                        disabled={isPending}
                        onClick={() => void handleRemove(job.id)}
                      >
                        Confirm remove
                      </button>
                      <button
                        type="button"
                        disabled={isPending}
                        onClick={() => setConfirmingJobId(null)}
                      >
                        Cancel
                      </button>
                    </div>
                  )}
                </article>
              );
            })}
          </div>

          {totalPages > 1 && (
            <nav
              className="saved-jobs__pagination"
              aria-label="Saved jobs pages"
            >
              <button
                type="button"
                disabled={page === 1}
                onClick={() => setPage((current) => current - 1)}
              >
                Previous
              </button>
              <span>
                Page {page} of {totalPages}
              </span>
              <button
                type="button"
                disabled={page === totalPages}
                onClick={() => setPage((current) => current + 1)}
              >
                Next
              </button>
            </nav>
          )}
        </>
      )}
    </section>
  );
}
