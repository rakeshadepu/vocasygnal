import { useEffect, useState, type FormEvent } from "react";
import { useTheme } from "./hooks/useTheme";
import { getLearningProgress } from "./services/learningProgressApi";
import type { LearningProgressResponse } from "./types/learningProgress";
import DashboardHeader from "./components/dashboard/DashboardHeader";
import DashboardOverview from "./components/dashboard/DashboardOverview";
import LearningAnalytics from "./components/dashboard/LearningAnalytics";
import SkillProgress from "./components/dashboard/SkillProgress";
import RecentActivity from "./components/dashboard/RecentActivity";
import "./App.css";


function App() {
  const [candidateInput, setCandidateInput] = useState("");
  const [candidateId, setCandidateId] = useState("");
  const [data, setData] = useState<LearningProgressResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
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
      setError("Enter a candidate ID to view learning progress.");
      return;
    }

    setCandidateId(trimmedId);
  }

  return (
    <main className="dashboard">
      <DashboardHeader
        preference={preference}
        resolvedTheme={resolvedTheme}
        onPreferenceChange={setPreference}
      />

      <section className="page-heading">
        <div>
          <p className="eyebrow">YOUR DEVELOPMENT</p>
          <h1>Learning dashboard</h1>
          <p className="subtitle">
            Track your goals, build skills, and keep your learning on course.
          </p>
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
              {loading ? "Loading..." : "View progress"}
            </button>
          </div>
          <span id="candidate-help">
            Use the candidate ID from your VocaSygnal profile.
          </span>
        </form>
      </section>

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

      <footer className="footer">
        <span>VocaSygnal</span>
        <span>Build your skills. Shape your next opportunity.</span>
      </footer>
    </main>
  );
}

export default App;
