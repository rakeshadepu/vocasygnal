import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import App from "./App";
import { getLearningProgress } from "./services/learningProgressApi";
import type { LearningProgressResponse } from "./types/learningProgress";

vi.mock("./services/learningProgressApi", () => ({
  getLearningProgress: vi.fn(),
}));

vi.mock("./components/roadmap/LearningRoadmap", () => ({
  default: ({ candidateId }: { candidateId: string }) => (
    <div data-testid="learning-roadmap">Roadmap for {candidateId}</div>
  ),
}));

vi.mock("./hooks/useTheme", () => ({
  useTheme: () => ({
    preference: "system",
    setPreference: vi.fn(),
    resolvedTheme: "light",
  }),
}));

const mockProgress: LearningProgressResponse = {
  candidate_id: "candidate-123",
  overview: {
    total_goals: 2,
    completed_goals: 1,
    in_progress_goals: 1,
    planned_goals: 0,
    completion_percentage: 50,
  },
  hours: {
    total_estimated_hours: 40,
    completed_hours: 20,
    remaining_hours: 20,
  },
  resources: {
    total_resources: 2,
    completed_resources: 1,
    in_progress_resources: 1,
    planned_resources: 0,
    completion_percentage: 50,
  },
  milestones: {
    total_milestones: 2,
    completed_milestones: 1,
    in_progress_milestones: 1,
    planned_milestones: 0,
    completion_percentage: 50,
  },
  milestone_hours: {
    total_estimated_hours: 20,
    completed_hours: 10,
    remaining_hours: 10,
    completion_percentage: 50,
  },
  skill_progress: [],
  recent_activity: [],
};

const mockedGetLearningProgress = vi.mocked(getLearningProgress);

describe("App", () => {
  beforeEach(() => {
    mockedGetLearningProgress.mockReset();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("renders the initial welcome state", () => {
    render(<App />);

    expect(
      screen.getByRole("heading", { name: "Learning dashboard" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", {
        name: "Your learning journey starts here",
      }),
    ).toBeInTheDocument();

    expect(screen.getByLabelText("Candidate ID")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "View progress" }),
    ).toBeInTheDocument();

    expect(mockedGetLearningProgress).not.toHaveBeenCalled();
  });

  it("loads progress after submitting a candidate ID", async () => {
    mockedGetLearningProgress.mockResolvedValue(mockProgress);

    render(<App />);

    fireEvent.change(screen.getByLabelText("Candidate ID"), {
      target: { value: "candidate-123" },
    });

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    expect(
      await screen.findByRole("heading", { name: "Learning overview" }),
    ).toBeInTheDocument();

    expect(mockedGetLearningProgress).toHaveBeenCalledWith(
      "candidate-123",
      expect.any(AbortSignal),
    );
  });

  it("trims whitespace from the candidate ID before submitting", async () => {
    mockedGetLearningProgress.mockResolvedValue(mockProgress);

    render(<App />);

    fireEvent.change(screen.getByLabelText("Candidate ID"), {
      target: { value: "  candidate-123  " },
    });

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    await waitFor(() => {
      expect(mockedGetLearningProgress).toHaveBeenCalledWith(
        "candidate-123",
        expect.any(AbortSignal),
      );
    });
  });

  it("shows a loading state while the request is pending", async () => {
    let resolveRequest!: (value: LearningProgressResponse) => void;

    mockedGetLearningProgress.mockReturnValue(
      new Promise((resolve) => {
        resolveRequest = resolve;
      }),
    );

    render(<App />);

    fireEvent.change(screen.getByLabelText("Candidate ID"), {
      target: { value: "candidate-123" },
    });

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    expect(screen.getByRole("status")).toHaveTextContent(
      "Loading your learning data...",
    );

    expect(screen.getByRole("button", { name: "Loading..." })).toBeDisabled();

    resolveRequest(mockProgress);

    expect(
      await screen.findByRole("heading", { name: "Learning overview" }),
    ).toBeInTheDocument();
  });

  it("shows an error when the API request fails", async () => {
    mockedGetLearningProgress.mockRejectedValue(
      new Error("Candidate not found"),
    );

    render(<App />);

    fireEvent.change(screen.getByLabelText("Candidate ID"), {
      target: { value: "unknown-candidate" },
    });

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Candidate not found",
    );

    expect(
      screen.getByText("Could not load learning progress"),
    ).toBeInTheDocument();
  });

  it("shows a validation message when the candidate ID is empty", () => {
    render(<App />);

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Enter a candidate ID to view learning progress.",
    );

    expect(mockedGetLearningProgress).not.toHaveBeenCalled();
  });

  it("renders the dashboard when the candidate has no learning goals", async () => {
    const emptyProgress: LearningProgressResponse = {
      ...mockProgress,
      overview: {
        total_goals: 0,
        completed_goals: 0,
        in_progress_goals: 0,
        planned_goals: 0,
        completion_percentage: 0,
      },
    };

    mockedGetLearningProgress.mockResolvedValue(emptyProgress);

    render(<App />);

    fireEvent.change(screen.getByLabelText("Candidate ID"), {
      target: { value: "candidate-123" },
    });

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    expect(
      await screen.findByRole("heading", { name: "Learning overview" }),
    ).toBeInTheDocument();

    expect(
        screen.getByText(
        "No skill goals found. Create a learning goal to see progress here.",
        ),
    ).toBeInTheDocument();
    expect(
      screen.getByText("No recent learning activity yet."),
    ).toBeInTheDocument();
  });

  it("shows navigation after submitting a candidate ID", async () => {
    mockedGetLearningProgress.mockResolvedValue(mockProgress);

    render(<App />);

    fireEvent.change(screen.getByLabelText("Candidate ID"), {
      target: { value: "candidate-123" },
    });

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    await screen.findByRole("heading", { name: "Learning overview" });

    expect(
      screen.getByRole("button", { name: "Learning dashboard" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Learning roadmap" }),
    ).toBeInTheDocument();
  });

  it("switches from dashboard to learning roadmap", async () => {
    mockedGetLearningProgress.mockResolvedValue(mockProgress);

    render(<App />);

    fireEvent.change(screen.getByLabelText("Candidate ID"), {
      target: { value: "candidate-123" },
    });

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    await screen.findByRole("heading", { name: "Learning overview" });

    fireEvent.click(screen.getByRole("button", { name: "Learning roadmap" }));

    expect(screen.getByTestId("learning-roadmap")).toHaveTextContent(
      "Roadmap for candidate-123",
    );

    expect(
      screen.queryByRole("heading", { name: "Learning overview" }),
    ).not.toBeInTheDocument();
  });

  it("switches back from roadmap to dashboard", async () => {
    mockedGetLearningProgress.mockResolvedValue(mockProgress);

    render(<App />);

    fireEvent.change(screen.getByLabelText("Candidate ID"), {
      target: { value: "candidate-123" },
    });

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    await screen.findByRole("heading", { name: "Learning overview" });

    fireEvent.click(screen.getByRole("button", { name: "Learning roadmap" }));

    expect(screen.getByTestId("learning-roadmap")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Learning dashboard" }));

    expect(
      screen.getByRole("heading", { name: "Learning overview" }),
    ).toBeInTheDocument();

    expect(screen.queryByTestId("learning-roadmap")).not.toBeInTheDocument();
  });

  it("keeps the dashboard as the default view after loading a candidate", async () => {
    mockedGetLearningProgress.mockResolvedValue(mockProgress);

    render(<App />);

    fireEvent.change(screen.getByLabelText("Candidate ID"), {
      target: { value: "candidate-123" },
    });

    fireEvent.click(screen.getByRole("button", { name: "View progress" }));

    expect(
      await screen.findByRole("heading", { name: "Learning overview" }),
    ).toBeInTheDocument();

    expect(screen.queryByTestId("learning-roadmap")).not.toBeInTheDocument();
  });
});
