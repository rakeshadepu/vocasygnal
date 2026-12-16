import { useCallback, useEffect, useRef, useState } from "react";
import {
  getCandidateRecommendations,
  getRecommendationExplanation,
  getRecommendationFeedback,
  setRecommendationFeedback,
} from "../../services/recommendationsApi";
import type {
  FeedbackStatus,
  RecommendationExplanation,
  RecommendationFilters as Filters,
} from "../../types/recommendations";
import RecommendationCard from "./RecommendationCard";
import RecommendationDetails from "./RecommendationDetails";
import RecommendationFilters from "./RecommendationFilters";
import "./recommendations.css";

interface JobRecommendationsProps {
  candidateId: string;
}

const PAGE_SIZE = 10;

function getErrorMessage(error: unknown, fallback: string): string {
  return error instanceof Error ? error.message : fallback;
}

function JobRecommendations({ candidateId }: JobRecommendationsProps) {
  const [filters, setFilters] = useState<Filters>({
    location: "",
    employment_type: "",
    min_match: 0,
  });

  const [appliedFilters, setAppliedFilters] = useState<Filters>({
    location: "",
    employment_type: "",
    min_match: 0,
  });

  const [page, setPage] = useState(1);
  const [refreshKey, setRefreshKey] = useState(0);

  const [recommendations, setRecommendations] = useState<Awaited<
    ReturnType<typeof getCandidateRecommendations>
  > | null>(null);

  const [feedbackByJob, setFeedbackByJob] = useState<
    Record<string, FeedbackStatus>
  >({});

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [expandedJobId, setExpandedJobId] = useState<string | null>(null);
  const [explanations, setExplanations] = useState<
    Record<string, RecommendationExplanation>
  >({});
  const [explanationLoadingJobId, setExplanationLoadingJobId] = useState<
    string | null
  >(null);
  const [explanationError, setExplanationError] = useState("");

  const explanationController = useRef<AbortController | null>(null);

  const [feedbackLoadingJobId, setFeedbackLoadingJobId] = useState<
    string | null
  >(null);
  const [feedbackError, setFeedbackError] = useState("");

  const loadRecommendations = useCallback(
    async (signal: AbortSignal) => {
      setLoading(true);
      setError("");

      try {
        const [recommendationsResult, feedbackResult] =
          await Promise.allSettled([
            getCandidateRecommendations(
              candidateId,
              {
                ...appliedFilters,
                page,
                page_size: PAGE_SIZE,
              },
              signal,
            ),
            getRecommendationFeedback(candidateId, 1, 100, signal),
          ]);

        if (signal.aborted) return;

        if (recommendationsResult.status === "rejected") {
          throw recommendationsResult.reason;
        }

        setRecommendations(recommendationsResult.value);

        if (feedbackResult.status === "fulfilled") {
          const feedbackMap: Record<string, FeedbackStatus> = {};

          feedbackResult.value.items.forEach((item) => {
            feedbackMap[item.job_id] = item.status;
          });

          setFeedbackByJob(feedbackMap);
        } else {
          setFeedbackByJob({});
        }
      } catch (err) {
        if (signal.aborted) return;

        setRecommendations(null);
        setError(
          getErrorMessage(
            err,
            "Something went wrong while loading recommendations.",
          ),
        );
      } finally {
        if (!signal.aborted) {
          setLoading(false);
        }
      }
    },
    [candidateId, appliedFilters, page],
  );

  useEffect(() => {
    const controller = new AbortController();

    void (async () => {
      await Promise.resolve();
      await loadRecommendations(controller.signal);
    })();

    return () => controller.abort();
  }, [loadRecommendations, refreshKey]);

  useEffect(() => {
    return () => {
      explanationController.current?.abort();
    };
  }, []);

  async function handleFeedback(jobId: string, status: FeedbackStatus) {
    setFeedbackLoadingJobId(jobId);
    setFeedbackError("");

    try {
      await setRecommendationFeedback(candidateId, jobId, status);

      setFeedbackByJob((current) => ({
        ...current,
        [jobId]: status,
      }));

      setLoading(true);
      setRefreshKey((current) => current + 1);
    } catch (err) {
      setFeedbackError(getErrorMessage(err, "Could not save your feedback."));
    } finally {
      setFeedbackLoadingJobId(null);
    }
  }

  async function loadExplanation(jobId: string) {
    explanationController.current?.abort();

    const controller = new AbortController();
    explanationController.current = controller;

    setExplanationLoadingJobId(jobId);
    setExplanationError("");

    try {
      const result = await getRecommendationExplanation(
        candidateId,
        jobId,
        controller.signal,
      );

      if (controller.signal.aborted) return;

      setExplanations((current) => ({
        ...current,
        [jobId]: result,
      }));
    } catch (err) {
      if (controller.signal.aborted) return;

      setExplanationError(
        getErrorMessage(err, "Could not load the recommendation explanation."),
      );
    } finally {
      if (!controller.signal.aborted) {
        setExplanationLoadingJobId(null);
      }
    }
  }

  async function handleViewDetails(jobId: string) {
    if (expandedJobId === jobId) {
      explanationController.current?.abort();
      setExplanationLoadingJobId(null);
      setExpandedJobId(null);
      setExplanationError("");
      return;
    }

    explanationController.current?.abort();
    setExpandedJobId(jobId);
    setExplanationError("");

    if (explanations[jobId]) return;

    await loadExplanation(jobId);
  }

  function handleApplyFilters() {
    setLoading(true);
    setPage(1);
    setAppliedFilters({ ...filters });
    setExpandedJobId(null);
    setRefreshKey((current) => current + 1);
  }

  function handleResetFilters() {
    const defaults: Filters = {
      location: "",
      employment_type: "",
      min_match: 0,
    };

    setLoading(true);
    setFilters(defaults);
    setAppliedFilters(defaults);
    setPage(1);
    setExpandedJobId(null);
    setRefreshKey((current) => current + 1);
  }

  function handleRetry() {
    setLoading(true);
    setRefreshKey((current) => current + 1);
  }

  function handleExplanationRetry(jobId: string) {
    setExplanations((current) => {
      const updated = { ...current };
      delete updated[jobId];
      return updated;
    });

    void loadExplanation(jobId);
  }

  return (
    <section className="job-recommendations">
      <div className="recommendations-intro">
        <div>
          <p className="eyebrow">YOUR NEXT OPPORTUNITY</p>
          <h2>Personalized job recommendations</h2>
          <p>
            Discover opportunities ranked by your skills, experience and
            feedback.
          </p>
        </div>

        {recommendations && !loading && (
          <div className="recommendations-total">
            <strong>{recommendations.total}</strong>
            <span>matching opportunities</span>
          </div>
        )}
      </div>

      <RecommendationFilters
        filters={filters}
        onChange={setFilters}
        onApply={handleApplyFilters}
        onReset={handleResetFilters}
        loading={loading}
      />

      {feedbackError && (
        <div className="recommendation-feedback-error" role="alert">
          {feedbackError}
        </div>
      )}

      {loading && (
        <div className="recommendations-state" role="status">
          <span className="recommendations-spinner" aria-hidden="true" />
          Finding opportunities that match your profile...
        </div>
      )}

      {!loading && error && (
        <div
          className="recommendations-state recommendations-error"
          role="alert"
        >
          <h3>Could not load recommendations</h3>
          <p>
            {error.includes("Candidate has no skills")
              ? "Add skills to your candidate profile before requesting personalized recommendations."
              : error}
          </p>
          <button type="button" onClick={handleRetry}>
            Try again
          </button>
        </div>
      )}

      {!loading && !error && recommendations && (
        <>
          {recommendations.items.length === 0 ? (
            <div className="recommendations-state recommendations-empty">
              <h3>No matching jobs found</h3>
              <p>
                Try adjusting your location, employment type or minimum match
                filters.
              </p>
              <button type="button" onClick={handleResetFilters}>
                Clear filters
              </button>
            </div>
          ) : (
            <div className="recommendation-list">
              {recommendations.items.map((recommendation) => {
                const jobId = recommendation.job.id;
                const isExpanded = expandedJobId === jobId;

                return (
                  <RecommendationCard
                    key={jobId}
                    recommendation={recommendation}
                    feedbackStatus={feedbackByJob[jobId]}
                    feedbackLoading={feedbackLoadingJobId === jobId}
                    onFeedback={handleFeedback}
                    onViewDetails={handleViewDetails}
                    detailsOpen={isExpanded}
                  >
                    <RecommendationDetails
                      explanation={explanations[jobId] ?? null}
                      loading={explanationLoadingJobId === jobId}
                      error={isExpanded ? explanationError : ""}
                    />

                    {isExpanded && explanationError && (
                      <button
                        type="button"
                        className="recommendation-details-retry"
                        onClick={() => handleExplanationRetry(jobId)}
                      >
                        Retry explanation
                      </button>
                    )}
                  </RecommendationCard>
                );
              })}
            </div>
          )}

          {recommendations.total_pages > 1 && (
            <nav
              className="recommendation-pagination"
              aria-label="Recommendation pages"
            >
              <button
                type="button"
                disabled={page <= 1 || loading}
                onClick={() => {
                  setLoading(true);
                  setPage((current) => current - 1);
                  setExpandedJobId(null);
                }}
              >
                Previous
              </button>

              <span>
                Page {recommendations.page} of {recommendations.total_pages}
              </span>

              <button
                type="button"
                disabled={page >= recommendations.total_pages || loading}
                onClick={() => {
                  setLoading(true);
                  setPage((current) => current + 1);
                  setExpandedJobId(null);
                }}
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

export default JobRecommendations;
