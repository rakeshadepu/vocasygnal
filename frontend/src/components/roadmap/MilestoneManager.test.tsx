import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import MilestoneManager from "./MilestoneManager";
import type {
  LearningGoal,
  LearningMilestone,
} from "../../types/learningRoadmap";
import {
  createLearningMilestone,
  getLearningMilestones,
  updateLearningMilestoneStatus,
} from "../../services/learningRoadmapApi";

vi.mock("../../services/learningRoadmapApi", () => ({
  createLearningMilestone: vi.fn(),
  getLearningMilestones: vi.fn(),
  updateLearningMilestoneStatus: vi.fn(),
}));

const goal: LearningGoal = {
  id: "goal-123",
  skill_id: "skill-123",
  skill_name: "Python",
  stage: "Foundation",
  estimated_hours: 20,
  jobs_requiring_skill: 50,
  demand_percentage: 75,
  priority: "high",
  status: "planned",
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

const milestone: LearningMilestone = {
  id: "milestone-123",
  goal_id: "goal-123",
  title: "Complete Python basics",
  description: "Learn variables, loops and functions.",
  estimated_hours: 5,
  status: "planned",
  completed_at: null,
  created_at: "2026-01-01T00:00:00Z",
  updated_at: "2026-01-01T00:00:00Z",
};

const updatedMilestone: LearningMilestone = {
  ...milestone,
  status: "completed",
  completed_at: "2026-01-02T00:00:00Z",
};

function renderManager() {
  const onClose = vi.fn();
  const onChanged = vi.fn();

  render(
    <MilestoneManager
      candidateId="candidate-123"
      goal={goal}
      onClose={onClose}
      onChanged={onChanged}
    />,
  );

  return { onClose, onChanged };
}

describe("MilestoneManager", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(getLearningMilestones).mockResolvedValue([milestone]);
    vi.mocked(createLearningMilestone).mockResolvedValue(milestone);
    vi.mocked(updateLearningMilestoneStatus).mockResolvedValue(
      updatedMilestone,
    );
  });

  it("renders the goal heading and milestone form", async () => {
    renderManager();

    expect(
      screen.getByRole("heading", { name: "Python milestones" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", { name: "Add a milestone" }),
    ).toBeInTheDocument();

    expect(
      await screen.findByText("Complete Python basics"),
    ).toBeInTheDocument();
  });

  it("displays the loading state", () => {
    vi.mocked(getLearningMilestones).mockReturnValue(new Promise(() => {}));

    renderManager();

    expect(screen.getByText("Loading milestones...")).toBeInTheDocument();
  });

  it("displays milestones returned by the API", async () => {
    renderManager();

    expect(
      await screen.findByText("Complete Python basics"),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Learn variables, loops and functions."),
    ).toBeInTheDocument();

    expect(screen.getByText("5 estimated hours")).toBeInTheDocument();
    expect(screen.getByText("Milestones (1)")).toBeInTheDocument();
  });

  it("displays the empty state when there are no milestones", async () => {
    vi.mocked(getLearningMilestones).mockResolvedValue([]);

    renderManager();

    expect(
      await screen.findByText(
        "No milestones yet. Add your first milestone above.",
      ),
    ).toBeInTheDocument();

    expect(screen.getByText("Milestones (0)")).toBeInTheDocument();
  });

  it("creates a milestone with trimmed input", async () => {
    const { onChanged } = renderManager();

    await screen.findByText("Complete Python basics");

    fireEvent.change(screen.getByLabelText("Title"), {
      target: { value: "  Build a Python project  " },
    });

    fireEvent.change(screen.getByLabelText("Description (optional)"), {
      target: { value: "  Create a small application.  " },
    });

    fireEvent.change(screen.getByLabelText("Estimated hours"), {
      target: { value: "8" },
    });

    fireEvent.click(screen.getByRole("button", { name: "Add milestone" }));

    await waitFor(() => {
      expect(createLearningMilestone).toHaveBeenCalledWith(
        "candidate-123",
        "goal-123",
        {
          title: "Build a Python project",
          description: "Create a small application.",
          estimated_hours: 8,
        },
      );
    });

    expect(
      await screen.findByText("Milestone created successfully."),
    ).toBeInTheDocument();

    expect(onChanged).toHaveBeenCalledOnce();
  });

  it("rejects a whitespace-only milestone title", async () => {
    renderManager();

    await screen.findByText("Complete Python basics");

    fireEvent.change(screen.getByLabelText("Title"), {
      target: { value: "   " },
    });

    fireEvent.submit(document.querySelector("form")!);

    expect(
      await screen.findByText("Enter a milestone title."),
    ).toBeInTheDocument();

    expect(createLearningMilestone).not.toHaveBeenCalled();
  });

  it("rejects invalid estimated hours", async () => {
    renderManager();

    await screen.findByText("Complete Python basics");

    fireEvent.change(screen.getByLabelText("Title"), {
      target: { value: "Learn testing" },
    });

    fireEvent.change(screen.getByLabelText("Estimated hours"), {
      target: { value: "1.5" },
    });

    fireEvent.submit(document.querySelector("form")!);

    expect(
      await screen.findByText(
        "Estimated hours must be a positive whole number.",
      ),
    ).toBeInTheDocument();

    expect(createLearningMilestone).not.toHaveBeenCalled();
  });

  it("updates milestone status", async () => {
    const { onChanged } = renderManager();

    await screen.findByText("Complete Python basics");

    fireEvent.change(
      screen.getByRole("combobox", {
        name: "Status for Complete Python basics",
      }),
      { target: { value: "completed" } },
    );

    await waitFor(() => {
      expect(updateLearningMilestoneStatus).toHaveBeenCalledWith(
        "candidate-123",
        "goal-123",
        "milestone-123",
        "completed",
      );
    });

    expect(
      await screen.findByText("Milestone status updated."),
    ).toBeInTheDocument();

    expect(onChanged).toHaveBeenCalledOnce();
  });

  it("displays an error when loading milestones fails", async () => {
    vi.mocked(getLearningMilestones).mockRejectedValue(
      new Error("Unable to load milestones."),
    );

    renderManager();

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Unable to load milestones.",
    );
  });

  it("displays an error when milestone creation fails", async () => {
    vi.mocked(createLearningMilestone).mockRejectedValue(
      new Error("Milestone already exists."),
    );

    renderManager();

    await screen.findByText("Complete Python basics");

    fireEvent.change(screen.getByLabelText("Title"), {
      target: { value: "Learn testing" },
    });

    fireEvent.click(screen.getByRole("button", { name: "Add milestone" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Milestone already exists.",
    );
  });

  it("closes the manager when Close is clicked", () => {
    const { onClose } = renderManager();

    fireEvent.click(screen.getByRole("button", { name: "Close" }));

    expect(onClose).toHaveBeenCalledOnce();
  });
});
