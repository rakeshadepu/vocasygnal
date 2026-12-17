import { useEffect, useState } from "react";
import ApplicationMetrics from "./ApplicationMetrics";
import ApplicationStatusDistribution from "./ApplicationStatusDistribution";
import FollowUpWorkspace from "../followups/FollowUpWorkspace";
import ApplicationTimeline from "../timeline/ApplicationTimeline";
import { getApplicationInsights } from "../../../services/applicationInsightsApi";
import { getApplications } from "../../../services/jobApplicationsApi";
import type { ApplicationInsights as ApplicationInsightsData } from "../../../types/applicationInsights";
import type { JobApplication } from "../../../types/jobApplications";
import "./ApplicationInsights.css";

interface Props {
  candidateId: string;
}

export default function ApplicationInsights({ candidateId }: Props) {
  const [insights, setInsights] = useState<ApplicationInsightsData | null>(
    null,
  );
  const [applications, setApplications] = useState<JobApplication[]>([]);
  const [selectedApplicationId, setSelectedApplicationId] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function loadInsights() {
      setLoading(true);
      setError("");

      try {
        const [insightsResult, applicationsResult] = await Promise.all([
          getApplicationInsights(candidateId, controller.signal),
          getApplications(
            candidateId,
            { page: 1, page_size: 100 },
            controller.signal,
          ),
        ]);

        if (controller.signal.aborted) return;

        setInsights(insightsResult);
        setApplications(applicationsResult.items);

        setSelectedApplicationId((current) => {
          if (
            current &&
            applicationsResult.items.some((item) => item.id === current)
          ) {
            return current;
          }

          return applicationsResult.items[0]?.id ?? "";
        });
      } catch (err) {
        if (controller.signal.aborted) return;

        setError(
          err instanceof Error
            ? err.message
            : "Could not load application insights.",
        );
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }

    void loadInsights();

    return () => controller.abort();
  }, [candidateId, refreshKey]);

  const selectedApplication = applications.find(
    (application) => application.id === selectedApplicationId,
  );

  return (
    <main className="application-insights-page">
      <header className="insights-toolbar">
        <div>
          <p className="applications-eyebrow">YOUR JOB SEARCH</p>
          <h2>Application insights</h2>
          <p className="applications-description">
            Understand your application progress, manage follow-ups, and review
            every recorded status change.
          </p>
        </div>

        <button
          type="button"
          className="application-secondary-button"
          onClick={() => setRefreshKey((current) => current + 1)}
          disabled={loading}
        >
          Refresh insights
        </button>
      </header>

      {error && (
        <div className="application-error" role="alert">
          <span>{error}</span>
          <button
            type="button"
            onClick={() => setRefreshKey((current) => current + 1)}
          >
            Retry
          </button>
        </div>
      )}

      {loading ? (
        <div className="application-state" role="status">
          Loading application insights...
        </div>
      ) : insights ? (
        <>
          <ApplicationMetrics insights={insights} />
          <ApplicationStatusDistribution insights={insights} />

          <FollowUpWorkspace
            candidateId={candidateId}
            onSelectApplication={(application) => {
              setSelectedApplicationId(application.id);
              document
                .getElementById("application-timeline")
                ?.scrollIntoView({ behavior: "smooth", block: "start" });
            }}
          />

          <section
            className="insights-panel timeline-section"
            id="application-timeline"
          >
            <div className="insights-panel-heading">
              <div>
                <h2>Application history</h2>
                <p>Select an application to see its recorded status changes.</p>
              </div>
            </div>

            {applications.length === 0 ? (
              <div className="application-empty">
                <h3>No applications yet</h3>
                <p>
                  Add an application in Application tracking to see its history.
                </p>
              </div>
            ) : (
              <>
                <label className="timeline-application-select">
                  Choose application
                  <select
                    value={selectedApplicationId}
                    onChange={(event) =>
                      setSelectedApplicationId(event.target.value)
                    }
                  >
                    {applications.map((application) => (
                      <option key={application.id} value={application.id}>
                        {application.job.company.name} — {application.job.title}
                      </option>
                    ))}
                  </select>
                </label>

                {selectedApplication && (
                  <ApplicationTimeline
                    candidateId={candidateId}
                    applicationId={selectedApplication.id}
                    applicationTitle={`${selectedApplication.job.company.name} — ${selectedApplication.job.title}`}
                  />
                )}
              </>
            )}
          </section>
        </>
      ) : (
        <div className="application-empty">
          <h3>Insights are not available</h3>
          <p>Try refreshing the page.</p>
        </div>
      )}
    </main>
  );
}
