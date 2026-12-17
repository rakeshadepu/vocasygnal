import { useEffect, useState, type FormEvent } from "react";
import { useTheme } from "./hooks/useTheme";
import { getLearningProgress } from "./services/learningProgressApi";
import type { LearningProgressResponse } from "./types/learningProgress";
import DashboardHeader from "./components/dashboard/DashboardHeader";
import DashboardOverview from "./components/dashboard/DashboardOverview";
import LearningAnalytics from "./components/dashboard/LearningAnalytics";
import SkillProgress from "./components/dashboard/SkillProgress";
import RecentActivity from "./components/dashboard/RecentActivity";
import LearningRoadmap from "./components/roadmap/LearningRoadmap";
import JobRecommendations from "./components/recommendations/JobRecommendations";
import RecommendationAnalytics from "./components/analytics/RecommendationAnalytics";
import { SavedJobs } from "./components/savedJobs/SavedJobs";
import "./App.css";
import ApplicationTracking from "./components/applications/ApplicationTracking";
import ApplicationInsights from "./components/applications/insights/ApplicationInsights";
import InterviewWorkspace from "./components/applications/interviews/InterviewWorkspace";

type ActiveView =
  | "dashboard"
  | "roadmap"
  | "recommendations"
  | "saved"
  | "analytics"
  | "applications"
  | "applicationInsights"
  | "interviews";

function App() {
  const [candidateInput, setCandidateInput] = useState("");
  const [candidateId, setCandidateId] = useState("");
  const [data, setData] = useState<LearningProgressResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [activeView, setActiveView] = useState<ActiveView>("dashboard");

  const { preference, setPreference, resolvedTheme } = useTheme();

  useEffect(() => {
    if (!candidateId) return;

    const controller = new AbortController();

    async function loadProgress() {
      setLoading(true);
      setError("");

      try {
        const result = await getLearningProgress(
          candidateId,
          controller.signal,
        );
        setData(result);
      } catch (err) {
        if (controller.signal.aborted) return;

        setData(null);
        setError(
          err instanceof Error
            ? err.message
            : "Something went wrong while loading your progress.",
        );
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    void loadProgress();

    return () => controller.abort();
  }, [candidateId]);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const trimmedId = candidateInput.trim();

    if (!trimmedId) {
      setError("Enter a candidate ID to continue.");
      return;
    }

    setCandidateId(trimmedId);
    setActiveView("dashboard");
  }

  const pageContent = {
    dashboard: {
      eyebrow: "YOUR DEVELOPMENT",
      title: "Learning dashboard",
      subtitle:
        "Track your goals, build skills, and keep your learning on course.",
    },
    roadmap: {
      eyebrow: "YOUR LEARNING PLAN",
      title: "Learning roadmap",
      subtitle: "Turn your skill gaps into a structured learning plan.",
    },
    recommendations: {
      eyebrow: "YOUR NEXT OPPORTUNITY",
      title: "Job recommendations",
      subtitle: "Discover opportunities matched to your skills and experience.",
    },
    applications: {
      eyebrow: "YOUR JOB SEARCH",
      title: "Application tracking",
      subtitle:
        "Track applications, manage interviews, and stay on top of follow-ups.",
    },
    applicationInsights: {
      eyebrow: "YOUR JOB SEARCH",
      title: "Application insights",
      subtitle:
        "Understand your application progress and stay on top of follow-ups.",
    },
    saved: {
      eyebrow: "YOUR SAVED OPPORTUNITIES",
      title: "Saved jobs",
      subtitle: "Manage the opportunities you want to revisit.",
    },
    analytics: {
      eyebrow: "RECOMMENDATION INSIGHTS",
      title: "Recommendation analytics",
      subtitle:
        "Measure recommendation quality and understand your feedback activity.",
    },
    interviews: {
      eyebrow: "YOUR HIRING JOURNEY",
      title: "Interviews & assessments",
      subtitle:
        "Prepare for interviews, track technical tasks, and manage every hiring stage.",
    },
  }[activeView];

  return (
    <main className="dashboard">
      <DashboardHeader
        preference={preference}
        resolvedTheme={resolvedTheme}
        onPreferenceChange={setPreference}
      />

      <section className="page-heading">
        <div>
          <p className="eyebrow">{pageContent.eyebrow}</p>
          <h1>{pageContent.title}</h1>
          <p className="subtitle">{pageContent.subtitle}</p>
        </div>

        <form className="candidate-form" onSubmit={handleSubmit}>
          <label htmlFor="candidate-id">Candidate ID</label>
          <div className="candidate-input-row">
            <input
              id="candidate-id"
              value={candidateInput}
              onChange={(event) => setCandidateInput(event.target.value)}
              placeholder="Enter your candidate UUID"
              aria-describedby="candidate-help"
            />
            <button type="submit" disabled={loading}>
              {loading ? "Loading..." : "Load candidate"}
            </button>
          </div>
          <span id="candidate-help">
            Use the candidate ID from your VocaSygnal profile.
          </span>
        </form>
      </section>

      {candidateId && (
        <nav className="page-navigation" aria-label="Main sections">
          <button
            type="button"
            className={activeView === "dashboard" ? "active" : ""}
            aria-current={activeView === "dashboard" ? "page" : undefined}
            onClick={() => setActiveView("dashboard")}
          >
            Learning dashboard
          </button>

          <button
            type="button"
            className={activeView === "roadmap" ? "active" : ""}
            aria-current={activeView === "roadmap" ? "page" : undefined}
            onClick={() => setActiveView("roadmap")}
          >
            Learning roadmap
          </button>

          <button
            type="button"
            className={activeView === "recommendations" ? "active" : ""}
            aria-current={activeView === "recommendations" ? "page" : undefined}
            onClick={() => setActiveView("recommendations")}
          >
            Job recommendations
          </button>

          <button
            type="button"
            className={activeView === "saved" ? "active" : ""}
            aria-current={activeView === "saved" ? "page" : undefined}
            onClick={() => setActiveView("saved")}
          >
            Saved jobs
          </button>

          <button
            type="button"
            className={activeView === "analytics" ? "active" : ""}
            aria-current={activeView === "analytics" ? "page" : undefined}
            onClick={() => setActiveView("analytics")}
          >
            Recommendation analytics
          </button>

          <button
            type="button"
            className={activeView === "applications" ? "active" : ""}
            aria-current={activeView === "applications" ? "page" : undefined}
            onClick={() => setActiveView("applications")}
          >
            Application tracking
          </button>
          <button
            type="button"
            className={activeView === "applicationInsights" ? "active" : ""}
            aria-current={
              activeView === "applicationInsights" ? "page" : undefined
            }
            onClick={() => setActiveView("applicationInsights")}
          >
            Application insights
          </button>
          <button
            type="button"
            className={activeView === "interviews" ? "active" : ""}
            aria-current={activeView === "interviews" ? "page" : undefined}
            onClick={() => setActiveView("interviews")}
          >
            Interviews & assessments
          </button>
        </nav>
      )}

      {activeView === "dashboard" && (
        <>
          {error && (
            <div className="state-message error-message" role="alert">
              <strong>Could not load learning progress</strong>
              <span>{error}</span>
            </div>
          )}

          {loading && (
            <div className="state-message" role="status">
              Loading your learning data...
            </div>
          )}

          {!data && !loading && !error && (
            <section className="welcome-panel">
              <div className="welcome-icon">↗</div>
              <h2>Your learning journey starts here</h2>
              <p>
                Enter your candidate ID above to see your learning goals,
                milestones, estimated hours, and recent activity.
              </p>
            </section>
          )}

          {data && !loading && (
            <>
              <DashboardOverview overview={data.overview} />
              <LearningAnalytics
                hours={data.hours}
                milestones={data.milestones}
                milestoneHours={data.milestone_hours}
              />
              <SkillProgress skills={data.skill_progress} />
              <RecentActivity activities={data.recent_activity} />
            </>
          )}
        </>
      )}

      {activeView === "roadmap" && candidateId && (
        <LearningRoadmap key={candidateId} candidateId={candidateId} />
      )}

      {activeView === "recommendations" && candidateId && (
        <JobRecommendations key={candidateId} candidateId={candidateId} />
      )}

      {activeView === "saved" && candidateId && (
        <SavedJobs key={candidateId} candidateId={candidateId} />
      )}

      {activeView === "analytics" && candidateId && (
        <RecommendationAnalytics key={candidateId} candidateId={candidateId} />
      )}

      {activeView === "applications" && candidateId && (
        <ApplicationTracking key={candidateId} candidateId={candidateId} />
      )}

      {activeView === "applicationInsights" && candidateId && (
        <ApplicationInsights key={candidateId} candidateId={candidateId} />
      )}

      {activeView === "interviews" && candidateId && (
        <InterviewWorkspace key={candidateId} candidateId={candidateId} />
      )}

      <footer className="footer">
        <span>VocaSygnal</span>
        <span>Build your skills. Shape your next opportunity.</span>
      </footer>
    </main>
  );
}

export default App;
