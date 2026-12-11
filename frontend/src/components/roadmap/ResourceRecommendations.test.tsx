import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { ResourceRecommendations } from "./ResourceRecommendations";
import {
  getRecommendedLearningResources,
  updateLearningResourceProgress,
} from "../../services/learningRoadmapApi";
import type { LearningResourceRecommendationResponse } from "../../types/learningRoadmap";

vi.mock("../../services/learningRoadmapApi", () => ({
  getRecommendedLearningResources: vi.fn(),
  updateLearningResourceProgress: vi.fn(),
}));

const response: LearningResourceRecommendationResponse = {
  candidate_id: "candidate-123",
  goal_id: "goal-123",
  skill_name: "Python",
  total_resources: 1,
  resources: [
    {
      resource: {
        id: "resource-123",
        title: "Python Official Tutorial",
        description: "Learn Python fundamentals and core concepts.",
        url: "https://docs.python.org/3/tutorial/",
        provider: "Python Software Foundation",
        resource_type: "documentation",
        difficulty: "beginner",
        cost_type: "free",
        estimated_hours: 5,
        skill_ids: ["skill-123"],
        skill_names: ["Python"],
      },
      progress_id: null,
      status: null,
      relevance_reason: "Recommended for your Python skill gap.",
    },
  ],
};

describe("ResourceRecommendations", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(getRecommendedLearningResources).mockResolvedValue(response);
    vi.mocked(updateLearningResourceProgress).mockResolvedValue({
      id: "progress-123",
      goal_id: "goal-123",
      resource_id: "resource-123",
      status: "completed",
    });
  });

  it("displays the loading state", () => {
    vi.mocked(getRecommendedLearningResources).mockReturnValue(
      new Promise(() => {}),
    );

    render(
      <ResourceRecommendations candidateId="candidate-123" goalId="goal-123" />,
    );

    expect(
      screen.getByText("Loading recommended resources..."),
    ).toBeInTheDocument();
  });

  it("loads and displays recommended resources", async () => {
    render(
      <ResourceRecommendations candidateId="candidate-123" goalId="goal-123" />,
    );

    expect(
      await screen.findByRole("heading", {
        name: "Recommended resources",
      }),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Learning materials for Python"),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", {
        name: "Python Official Tutorial",
      }),
    ).toBeInTheDocument();

    expect(screen.getByText("Python Software Foundation")).toBeInTheDocument();

    expect(
      screen.getByText("Learn Python fundamentals and core concepts."),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Recommended for your Python skill gap."),
    ).toBeInTheDocument();

    expect(screen.getByText("documentation")).toBeInTheDocument();
    expect(screen.getByText("beginner")).toBeInTheDocument();
    expect(screen.getByText("free")).toBeInTheDocument();
    expect(screen.getByText("5 hours")).toBeInTheDocument();
    expect(screen.getByText("1 resources")).toBeInTheDocument();
  });

  it("provides a safe external resource link", async () => {
    render(
      <ResourceRecommendations candidateId="candidate-123" goalId="goal-123" />,
    );

    const link = await screen.findByRole("link", {
      name: "Open resource",
    });

    expect(link).toHaveAttribute("href", "https://docs.python.org/3/tutorial/");
    expect(link).toHaveAttribute("target", "_blank");
    expect(link).toHaveAttribute("rel", "noopener noreferrer");
  });

  it("displays the empty state when no resources are available", async () => {
    vi.mocked(getRecommendedLearningResources).mockResolvedValue({
      ...response,
      total_resources: 0,
      resources: [],
    });

    render(
      <ResourceRecommendations candidateId="candidate-123" goalId="goal-123" />,
    );

    expect(
      await screen.findByText(
        "No learning resources are available for this skill yet.",
      ),
    ).toBeInTheDocument();
  });

  it("updates resource progress", async () => {
    render(
      <ResourceRecommendations candidateId="candidate-123" goalId="goal-123" />,
    );

    const progressSelect = await screen.findByRole("combobox", {
      name: "Progress for Python Official Tutorial",
    });

    fireEvent.change(progressSelect, {
      target: { value: "completed" },
    });

    await waitFor(() => {
      expect(updateLearningResourceProgress).toHaveBeenCalledWith(
        "candidate-123",
        "goal-123",
        "resource-123",
        "completed",
      );
    });

    expect(
      await screen.findByText("Resource progress updated."),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("combobox", {
        name: "Progress for Python Official Tutorial",
      }),
    ).toHaveValue("completed");
  });

  it("displays an error when loading resources fails", async () => {
    vi.mocked(getRecommendedLearningResources).mockRejectedValue(
      new Error("Unable to load resources."),
    );

    render(
      <ResourceRecommendations candidateId="candidate-123" goalId="goal-123" />,
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Unable to load resources.",
    );

    expect(
      screen.getByRole("button", { name: "Try again" }),
    ).toBeInTheDocument();
  });

  it("retries loading resources after an error", async () => {
    vi.mocked(getRecommendedLearningResources)
      .mockRejectedValueOnce(new Error("Temporary API error."))
      .mockResolvedValueOnce(response);

    render(
      <ResourceRecommendations candidateId="candidate-123" goalId="goal-123" />,
    );

    expect(await screen.findByText("Temporary API error.")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Try again" }));

    expect(
      await screen.findByRole("heading", {
        name: "Python Official Tutorial",
      }),
    ).toBeInTheDocument();

    expect(getRecommendedLearningResources).toHaveBeenCalledTimes(2);
  });

  it("displays an error when progress update fails", async () => {
    vi.mocked(updateLearningResourceProgress).mockRejectedValue(
      new Error("Unable to update progress."),
    );

    render(
      <ResourceRecommendations candidateId="candidate-123" goalId="goal-123" />,
    );

    const progressSelect = await screen.findByRole("combobox", {
      name: "Progress for Python Official Tutorial",
    });

    fireEvent.change(progressSelect, {
      target: { value: "completed" },
    });

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Unable to update progress.",
    );
  });

  it("renders a resource without optional description or estimated hours", async () => {
    const resourceWithoutOptionalFields: LearningResourceRecommendationResponse =
      {
        ...response,
        resources: [
          {
            ...response.resources[0],
            resource: {
              ...response.resources[0].resource,
              description: null,
              estimated_hours: null,
            },
          },
        ],
      };

    vi.mocked(getRecommendedLearningResources).mockResolvedValue(
      resourceWithoutOptionalFields,
    );

    render(
      <ResourceRecommendations candidateId="candidate-123" goalId="goal-123" />,
    );

    expect(
      await screen.findByRole("heading", {
        name: "Python Official Tutorial",
      }),
    ).toBeInTheDocument();

    expect(screen.queryByText("5 hours")).not.toBeInTheDocument();
  });
});
