import { useCallback, useEffect, useState, type FormEvent } from "react";
import type {
  LearningGoal,
  LearningMilestone,
  LearningStatus,
} from "../../types/learningRoadmap";
import {
  createLearningMilestone,
  getLearningMilestones,
  updateLearningMilestoneStatus,
} from "../../services/learningRoadmapApi";
import StatusBadge from "../common/StatusBadge";

interface MilestoneManagerProps {
  candidateId: string;
  goal: LearningGoal;
  onClose: () => void;
  onChanged: () => void;
}

const statuses: LearningStatus[] = ["planned", "in_progress", "completed"];

export default function MilestoneManager({
  candidateId,
  goal,
  onClose,
  onChanged,
}: MilestoneManagerProps) {
  const [milestones, setMilestones] = useState<LearningMilestone[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [hours, setHours] = useState("2");

  const loadMilestones = useCallback(
    async (signal?: AbortSignal) => {
      setLoading(true);
      setError("");

      try {
        const result = await getLearningMilestones(
          candidateId,
          goal.id,
          signal,
        );
        if (!signal?.aborted) setMilestones(result);
      } catch (err) {
        if (!signal?.aborted) {
          setError(
            err instanceof Error ? err.message : "Could not load milestones.",
          );
        }
      } finally {
        if (!signal?.aborted) setLoading(false);
      }
    },
    [candidateId, goal.id],
  );

  useEffect(() => {
    const controller = new AbortController();

    Promise.resolve().then(() => {
      if (!controller.signal.aborted) {
        void loadMilestones(controller.signal);
      }
    });

    return () => controller.abort();
  }, [loadMilestones]);

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSuccess("");

    const trimmedTitle = title.trim();
    const estimatedHours = Number(hours);

    if (!trimmedTitle) {
      setError("Enter a milestone title.");
      return;
    }

    if (!Number.isInteger(estimatedHours) || estimatedHours <= 0) {
      setError("Estimated hours must be a positive whole number.");
      return;
    }

    setSaving(true);

    try {
      await createLearningMilestone(candidateId, goal.id, {
        title: trimmedTitle,
        description: description.trim() || undefined,
        estimated_hours: estimatedHours,
      });

      setTitle("");
      setDescription("");
      setHours("2");
      setSuccess("Milestone created successfully.");
      await loadMilestones();
      onChanged();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not create milestone.",
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleStatusChange(
    milestoneId: string,
    status: LearningStatus,
  ) {
    setError("");
    setSuccess("");

    try {
      const updated = await updateLearningMilestoneStatus(
        candidateId,
        goal.id,
        milestoneId,
        status,
      );

      setMilestones((current) =>
        current.map((item) => (item.id === milestoneId ? updated : item)),
      );
      setSuccess("Milestone status updated.");
      onChanged();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not update milestone.",
      );
      await loadMilestones();
    }
  }

  return (
    <section
      className="panel milestone-manager"
      aria-labelledby="milestone-title"
    >
      <div className="panel-heading">
        <div>
          <p className="eyebrow">LEARNING PLAN</p>
          <h2 id="milestone-title">{goal.skill_name} milestones</h2>
        </div>
        <button type="button" className="secondary-button" onClick={onClose}>
          Close
        </button>
      </div>

      {error && (
        <p className="form-message error-message" role="alert">
          {error}
        </p>
      )}
      {success && (
        <p className="form-message success-message" role="status">
          {success}
        </p>
      )}

      <form className="milestone-form" onSubmit={handleCreate}>
        <h3>Add a milestone</h3>

        <label htmlFor="milestone-name">Title</label>
        <input
          id="milestone-name"
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          maxLength={200}
          required
        />

        <label htmlFor="milestone-description">Description (optional)</label>
        <textarea
          id="milestone-description"
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          rows={3}
        />

        <label htmlFor="milestone-hours">Estimated hours</label>
        <input
          id="milestone-hours"
          type="number"
          min="1"
          step="1"
          value={hours}
          onChange={(event) => setHours(event.target.value)}
          required
        />

        <button type="submit" disabled={saving}>
          {saving ? "Creating..." : "Add milestone"}
        </button>
      </form>

      <div className="milestone-list">
        <h3>Milestones ({milestones.length})</h3>

        {loading && <p role="status">Loading milestones...</p>}

        {!loading && milestones.length === 0 && (
          <p className="empty-text">
            No milestones yet. Add your first milestone above.
          </p>
        )}

        {!loading &&
          milestones.map((milestone) => (
            <article className="milestone-item" key={milestone.id}>
              <div>
                <h4>{milestone.title}</h4>
                {milestone.description && <p>{milestone.description}</p>}
                <span>{milestone.estimated_hours} estimated hours</span>
              </div>

              <div className="milestone-status">
                <StatusBadge status={milestone.status} />
                <label>
                  <span className="sr-only">Status for {milestone.title}</span>
                  <select
                    value={milestone.status}
                    onChange={(event) =>
                      void handleStatusChange(
                        milestone.id,
                        event.target.value as LearningStatus,
                      )
                    }
                  >
                    {statuses.map((status) => (
                      <option key={status} value={status}>
                        {status.replace("_", " ")}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
            </article>
          ))}
      </div>
    </section>
  );
}
