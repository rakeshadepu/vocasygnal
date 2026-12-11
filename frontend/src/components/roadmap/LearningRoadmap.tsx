import { useCallback, useEffect, useState } from "react";
import {
  generateLearningRoadmap,
  getLearningRoadmap,
  updateLearningGoalStatus,
} from "../../services/learningRoadmapApi";
import type {
  LearningGoal,
  LearningRoadmapResponse,
  LearningStatus,
} from "../../types/learningRoadmap";
import GoalCard from "./GoalCard";
import RoadmapOverview from "./RoadmapOverview";
import MilestoneManager from "./MilestoneManager";
import { ResourceRecommendations } from "./ResourceRecommendations";

interface LearningRoadmapProps {
  candidateId: string;
}

export default function LearningRoadmap({ candidateId }: LearningRoadmapProps) {
  const [roadmap, setRoadmap] = useState<LearningRoadmapResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [updatingGoalId, setUpdatingGoalId] = useState<string | null>(null);
  const [selectedGoal, setSelectedGoal] = useState<LearningGoal | null>(null);

  const loadRoadmap = useCallback(
    async (signal?: AbortSignal) => {
      setLoading(true);
      setError("");

      try {
        const result = await getLearningRoadmap(candidateId, signal);

        if (!signal?.aborted) {
          setRoadmap(result);
        }
      } catch (err) {
        if (!signal?.aborted) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load your learning roadmap.",
          );
        }
      } finally {
        if (!signal?.aborted) {
          setLoading(false);
        }
      }
    },
    [candidateId],
  );

  useEffect(() => {
    const controller = new AbortController();

    Promise.resolve().then(() => {
      if (!controller.signal.aborted) {
        void loadRoadmap(controller.signal);
      }
    });

    return () => controller.abort();
  }, [loadRoadmap]);

  const handleGenerate = async () => {
    setGenerating(true);
    setError("");
    setSuccess("");
    setSelectedGoal(null);

    try {
      const result = await generateLearningRoadmap(candidateId);
      setRoadmap(result);
      setSuccess("Your learning roadmap has been generated.");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to generate your learning roadmap.",
      );
    } finally {
      setGenerating(false);
    }
  };


  const handleGoalStatusChange = async (
    goalId: string,
    status: LearningStatus,
  ) => {
    setUpdatingGoalId(goalId);
    setError("");
    setSuccess("");

    try {
      await updateLearningGoalStatus(candidateId, goalId, status);

      await loadRoadmap();

      setSuccess("Goal status updated.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to update goal status.",
      );
    } finally {
      setUpdatingGoalId(null);
    }
  };


  const handleRoadmapChanged = () => {
    void loadRoadmap();
  };

  if (loading) {
    return (
      <section className="roadmap-page" aria-busy="true">
        <p role="status">Loading your learning roadmap...</p>
      </section>
    );
  }

  return (
    <section className="roadmap-page">
      <div className="roadmap-page-header">
        <div>
          <p className="eyebrow">CAREER DEVELOPMENT</p>
          <h1>Learning roadmap</h1>
          <p>Turn your skill gaps into a structured learning plan.</p>
        </div>

        <button
          type="button"
          onClick={() => void handleGenerate()}
          disabled={generating}
        >
          {generating ? "Generating..." : "Generate roadmap"}
        </button>
      </div>

      {error && (
        <div className="form-message error-message" role="alert">
          {error}
          <button
            type="button"
            className="text-button"
            onClick={() => void loadRoadmap()}
          >
            Retry
          </button>
        </div>
      )}

      {success && (
        <p className="form-message success-message" role="status">
          {success}
        </p>
      )}

      {!roadmap ? (
        <div className="panel roadmap-empty">
          <h2>Start your learning journey</h2>
          <p>
            Generate a personalized roadmap based on your candidate skills and
            current job-market requirements.
          </p>
          <button
            type="button"
            onClick={() => void handleGenerate()}
            disabled={generating}
          >
            {generating ? "Generating..." : "Create my roadmap"}
          </button>
        </div>
      ) : (
        <>
          <RoadmapOverview roadmap={roadmap} />

          {roadmap.goals.length === 0 ? (
            <div className="panel roadmap-empty">
              <h2>No learning goals found</h2>
              <p>
                Add recognized skills to your candidate profile and generate
                your roadmap again.
              </p>
            </div>
          ) : (
            <section
              className="roadmap-goals-section"
              aria-labelledby="roadmap-goals-title"
            >
              <div className="section-heading">
                <div>
                  <p className="eyebrow">YOUR NEXT STEPS</p>
                  <h2 id="roadmap-goals-title">Learning goals</h2>
                </div>
                <span>{roadmap.goals.length} goals</span>
              </div>

              <div className="roadmap-goals-grid">
                {roadmap.goals.map((goal) => (
                  <GoalCard
                    key={goal.id}
                    goal={goal}
                    updating={updatingGoalId === goal.id}
                    onStatusChange={handleGoalStatusChange}
                    onManage={setSelectedGoal}
                  />
                ))}
              </div>
            </section>
          )}
        </>
      )}

      {selectedGoal && (
        <div className="roadmap-management">
          <MilestoneManager
            candidateId={candidateId}
            goal={selectedGoal}
            onClose={() => setSelectedGoal(null)}
            onChanged={handleRoadmapChanged}
          />

          <ResourceRecommendations
            candidateId={candidateId}
            goalId={selectedGoal.id}
          />
        </div>
      )}
    </section>
  );
}
