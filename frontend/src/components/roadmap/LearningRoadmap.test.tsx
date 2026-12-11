import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import LearningRoadmap from "./LearningRoadmap";
import {
  generateLearningRoadmap,
  getLearningRoadmap,
  updateLearningGoalStatus,
} from "../../services/learningRoadmapApi";
import type { LearningRoadmapResponse } from "../../types/learningRoadmap";

vi.mock("../../services/learningRoadmapApi", () => ({
  generateLearningRoadmap: vi.fn(),
  getLearningRoadmap: vi.fn(),
  updateLearningGoalStatus: vi.fn(),
}));

vi.mock("./MilestoneManager", () => ({
  default: ({
    goal,
    onClose,
    onChanged,
  }: {
    goal: { skill_name: string };
    onClose: () => void;
    onChanged: () => void;
  }) => (
    <div>
      <h3>{goal.skill_name} milestone manager</h3>
      <button onClick={onChanged}>Refresh roadmap</button>
      <button onClick={onClose}>Close manager</button>
    </div>
  ),
}));

vi.mock("./ResourceRecommendations", () => ({
  ResourceRecommendations: ({ goalId }: { goalId: string }) => (
    <div>Resources for {goalId}</div>
  ),
}));

const goal = {
  id: "goal-123",
  skill_id: "skill-123",
  skill_name: "Python",
  stage: "Foundation",
  estimated_hours: 20,
  jobs_requiring_skill: 50,
  demand_percentage: 75,
  priority: "high",
  status: "planned" as const,
  created_at: "2026-01-01T00:00:00Z",
  updated_at: "2026-01-01T00:00:00Z",
  total_milestones: 1,
  completed_milestones: 0,
  milestone_completion_percentage: 0,
  prerequisites: [],
  missing_prerequisites: [],
  is_ready: true,
  is_blocked: false,
};

const roadmap: LearningRoadmapResponse = {
  candidate_id: "candidate-123",
  total_goals: 1,
  completed_goals: 0,
  in_progress_goals: 0,
  planned_goals: 1,
  total_estimated_hours: 20,
  completed_estimated_hours: 0,
  remaining_estimated_hours: 20,
  completion_percentage: 0,
  ready_goals: 1,
  blocked_goals: 0,
  goals: [goal],
};

const completedRoadmap: LearningRoadmapResponse = {
  ...roadmap,
  completed_goals: 1,
  planned_goals: 0,
  completed_estimated_hours: 20,
  remaining_estimated_hours: 0,
  completion_percentage: 100,
  goals: [{ ...goal, status: "completed" }],
};

describe("LearningRoadmap", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(getLearningRoadmap).mockResolvedValue(roadmap);
    vi.mocked(generateLearningRoadmap).mockResolvedValue(roadmap);
    vi.mocked(updateLearningGoalStatus).mockResolvedValue({
      ...goal,
      status: "completed",
    });
  });

  it("displays the loading state", () => {
    vi.mocked(getLearningRoadmap).mockReturnValue(new Promise(() => {}));

    render(<LearningRoadmap candidateId="candidate-123" />);

    expect(
      screen.getByText("Loading your learning roadmap..."),
    ).toBeInTheDocument();
  });

  it("loads and displays the roadmap", async () => {
    render(<LearningRoadmap candidateId="candidate-123" />);

    expect(
      await screen.findByRole("heading", {
        name: "Learning roadmap",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", { name: "Learning goals" }),
    ).toBeInTheDocument();

    expect(screen.getByRole("heading", { name: "Python" })).toBeInTheDocument();

    expect(getLearningRoadmap).toHaveBeenCalledWith(
      "candidate-123",
      expect.any(AbortSignal),
    );
  });

  it("generates a roadmap", async () => {
    render(<LearningRoadmap candidateId="candidate-123" />);

    await screen.findByRole("heading", { name: "Learning goals" });

    fireEvent.click(screen.getByRole("button", { name: "Generate roadmap" }));

    await waitFor(() => {
      expect(generateLearningRoadmap).toHaveBeenCalledWith("candidate-123");
    });

    expect(
      await screen.findByText("Your learning roadmap has been generated."),
    ).toBeInTheDocument();
  });

  it("updates goal status and reloads authoritative roadmap data", async () => {
    vi.mocked(getLearningRoadmap)
      .mockResolvedValueOnce(roadmap)
      .mockResolvedValueOnce(completedRoadmap);

    render(<LearningRoadmap candidateId="candidate-123" />);

    await screen.findByRole("heading", { name: "Python" });

    fireEvent.change(
      screen.getByRole("combobox", { name: "Status for Python" }),
      { target: { value: "completed" } },
    );

    await waitFor(() => {
      expect(updateLearningGoalStatus).toHaveBeenCalledWith(
        "candidate-123",
        "goal-123",
        "completed",
      );
    });

    await waitFor(() => {
      expect(getLearningRoadmap).toHaveBeenCalledTimes(2);
    });

    expect(await screen.findByText("Goal status updated.")).toBeInTheDocument();

    expect(screen.getByText("100.0%")).toBeInTheDocument();
  });

  it("opens and closes milestone management", async () => {
    render(<LearningRoadmap candidateId="candidate-123" />);

    await screen.findByRole("heading", { name: "Python" });

    fireEvent.click(
      screen.getByRole("button", {
        name: "Manage milestones & resources",
      }),
    );

    expect(
      screen.getByRole("heading", {
        name: "Python milestone manager",
      }),
    ).toBeInTheDocument();

    expect(screen.getByText("Resources for goal-123")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Close manager" }));

    expect(
      screen.queryByText("Resources for goal-123"),
    ).not.toBeInTheDocument();
  });

  it("refreshes roadmap data after milestone changes", async () => {
    render(<LearningRoadmap candidateId="candidate-123" />);

    await screen.findByRole("heading", { name: "Python" });

    fireEvent.click(
      screen.getByRole("button", {
        name: "Manage milestones & resources",
      }),
    );

    fireEvent.click(screen.getByRole("button", { name: "Refresh roadmap" }));

    await waitFor(() => {
      expect(getLearningRoadmap).toHaveBeenCalledTimes(2);
    });
  });

  it("displays an empty state when no roadmap exists", async () => {
    vi.mocked(getLearningRoadmap).mockResolvedValue(
      null as unknown as LearningRoadmapResponse,
    );

    render(<LearningRoadmap candidateId="candidate-123" />);

    expect(
      await screen.findByRole("heading", {
        name: "Start your learning journey",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Create my roadmap" }),
    ).toBeInTheDocument();
  });

  it("displays an empty state when the roadmap has no goals", async () => {
    vi.mocked(getLearningRoadmap).mockResolvedValue({
      ...roadmap,
      total_goals: 0,
      planned_goals: 0,
      ready_goals: 0,
      goals: [],
    });

    render(<LearningRoadmap candidateId="candidate-123" />);

    expect(
      await screen.findByRole("heading", {
        name: "No learning goals found",
      }),
    ).toBeInTheDocument();
  });

  it("displays an error and allows retrying", async () => {
    vi.mocked(getLearningRoadmap)
      .mockRejectedValueOnce(new Error("Roadmap service unavailable."))
      .mockResolvedValueOnce(roadmap);

    render(<LearningRoadmap candidateId="candidate-123" />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Roadmap service unavailable.",
    );

    fireEvent.click(screen.getByRole("button", { name: "Retry" }));

    expect(
      await screen.findByRole("heading", { name: "Python" }),
    ).toBeInTheDocument();

    expect(getLearningRoadmap).toHaveBeenCalledTimes(2);
  });

  it("displays an error when roadmap generation fails", async () => {
    vi.mocked(generateLearningRoadmap).mockRejectedValue(
      new Error("Candidate has no recognized skills."),
    );

    render(<LearningRoadmap candidateId="candidate-123" />);

    await screen.findByRole("heading", { name: "Learning roadmap" });

    fireEvent.click(screen.getByRole("button", { name: "Generate roadmap" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Candidate has no recognized skills.",
    );
  });
});
