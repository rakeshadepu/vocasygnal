import { useCallback, useEffect, useState } from "react";
import {
  getRecommendedLearningResources,
  updateLearningResourceProgress,
} from "../../services/learningRoadmapApi";
import type {
  LearningResourceRecommendation,
  LearningResourceRecommendationResponse,
} from "../../types/learningRoadmap";
import type { LearningStatus } from "../../types/learningProgress";
import  StatusBadge  from "../common/StatusBadge";

interface ResourceRecommendationsProps {
  candidateId: string;
  goalId: string;
}

export function ResourceRecommendations({
  candidateId,
  goalId,
}: ResourceRecommendationsProps) {
  const [data, setData] =
    useState<LearningResourceRecommendationResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [updatingResourceId, setUpdatingResourceId] = useState<string | null>(
    null,
  );
  const [success, setSuccess] = useState<string | null>(null);

  const loadResources = useCallback(
    async (signal?: AbortSignal) => {
      setLoading(true);
      setError(null);

      try {
        const result = await getRecommendedLearningResources(
          candidateId,
          goalId,
          signal,
        );

        if (!signal?.aborted) {
          setData(result);
        }
      } catch (err) {
        if (!signal?.aborted) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load recommended resources.",
          );
        }
      } finally {
        if (!signal?.aborted) {
          setLoading(false);
        }
      }
    },
    [candidateId, goalId],
  );

  useEffect(() => {
    const controller = new AbortController();

    Promise.resolve().then(() => {
      if (!controller.signal.aborted) {
        void loadResources(controller.signal);
      }
    });

    return () => controller.abort();
  }, [loadResources]);

  const handleStatusChange = async (
    resource: LearningResourceRecommendation,
    status: LearningStatus,
  ) => {
    setUpdatingResourceId(resource.resource.id);
    setError(null);
    setSuccess(null);

    try {
      await updateLearningResourceProgress(
        candidateId,
        goalId,
        resource.resource.id,
        status,
      );

      setData((current) => {
        if (!current) return current;

        return {
          ...current,
          resources: current.resources.map((item) =>
            item.resource.id === resource.resource.id
              ? { ...item, status }
              : item,
          ),
        };
      });

      setSuccess("Resource progress updated.");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to update resource progress.",
      );
    } finally {
      setUpdatingResourceId(null);
    }
  };

  if (loading) {
    return (
      <section className="roadmap-section" aria-busy="true">
        <p>Loading recommended resources...</p>
      </section>
    );
  }

  if (error && !data) {
    return (
      <section className="roadmap-section">
        <p className="error-message" role="alert">
          {error}
        </p>
        <button type="button" onClick={() => void loadResources()}>
          Try again
        </button>
      </section>
    );
  }

  if (!data || data.resources.length === 0) {
    return (
      <section className="roadmap-section">
        <h3>Recommended resources</h3>
        <p>No learning resources are available for this skill yet.</p>
      </section>
    );
  }

  return (
    <section className="roadmap-section">
      <div className="section-heading">
        <div>
          <h3>Recommended resources</h3>
          <p>Learning materials for {data.skill_name}</p>
        </div>
        <span className="resource-count">{data.total_resources} resources</span>
      </div>

      {error && (
        <p className="error-message" role="alert">
          {error}
        </p>
      )}
      {success && (
        <p className="success-message" role="status">
          {success}
        </p>
      )}

      <div className="resource-list">
        {data.resources.map((item) => {
          const resource = item.resource;
          const isUpdating = updatingResourceId === resource.id;

          return (
            <article className="resource-card" key={resource.id}>
              <div className="resource-card-header">
                <div>
                  <h4>{resource.title}</h4>
                  <p className="resource-provider">{resource.provider}</p>
                </div>

                {item.status && <StatusBadge status={item.status} />}
              </div>

              {resource.description && <p>{resource.description}</p>}

              <p className="resource-relevance">{item.relevance_reason}</p>

              <div className="resource-metadata">
                <span>{resource.resource_type}</span>
                <span>{resource.difficulty}</span>
                <span>{resource.cost_type}</span>
                {resource.estimated_hours !== null && (
                  <span>{resource.estimated_hours} hours</span>
                )}
              </div>

              <div className="resource-card-actions">
                <a
                  href={resource.url}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Open resource
                </a>

                <label>
                  <span className="sr-only">Progress for {resource.title}</span>
                  <select
                    value={item.status ?? ""}
                    disabled={isUpdating}
                    onChange={(event) => {
                      const value = event.target.value;

                      if (
                        value === "planned" ||
                        value === "in_progress" ||
                        value === "completed"
                      ) {
                        void handleStatusChange(item, value);
                      }
                    }}
                  >
                    <option value="">Not started</option>
                    <option value="planned">Planned</option>
                    <option value="in_progress">In progress</option>
                    <option value="completed">Completed</option>
                  </select>
                </label>

                {isUpdating && <span>Updating...</span>}
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
