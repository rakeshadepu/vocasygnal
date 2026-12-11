import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import RoadmapOverview from "./RoadmapOverview";

const roadmap = {
  candidate_id: "candidate-123",
  total_goals: 4,
  completed_goals: 1,
  in_progress_goals: 2,
  planned_goals: 1,
  total_estimated_hours: 100,
  completed_estimated_hours: 25,
  remaining_estimated_hours: 75,
  completion_percentage: 25,
  ready_goals: 3,
  blocked_goals: 1,
  goals: [],
};

describe("RoadmapOverview", () => {
  it("renders the roadmap overview heading", () => {
    render(<RoadmapOverview roadmap={roadmap} />);

    expect(
      screen.getByRole("heading", { name: /roadmap overview/i }),
    ).toBeInTheDocument();
  });

  it("displays the goal counts", () => {
    render(<RoadmapOverview roadmap={roadmap} />);

    expect(screen.getByText("4")).toBeInTheDocument();
    expect(screen.getByText("1")).toBeInTheDocument();
    expect(screen.getByText("75")).toBeInTheDocument();
  });

  it("displays the completion percentage", () => {
    render(<RoadmapOverview roadmap={roadmap} />);

    expect(screen.getByText("25.0%")).toBeInTheDocument();
  });

  it("displays ready and blocked goal counts", () => {
    render(<RoadmapOverview roadmap={roadmap} />);

    expect(screen.getByText(/3 ready/i)).toBeInTheDocument();
    expect(screen.getByText(/1 blocked/i)).toBeInTheDocument();
  });
});
