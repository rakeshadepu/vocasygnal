import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import DashboardOverview from "./DashboardOverview";
import type { LearningOverview } from "../../types/learningProgress";

const mockOverview: LearningOverview = {
  total_goals: 10,
  completed_goals: 4,
  in_progress_goals: 3,
  planned_goals: 3,
  completion_percentage: 40,
};

describe("DashboardOverview", () => {
  it("renders the learning overview heading", () => {
    render(<DashboardOverview overview={mockOverview} />);

    expect(
      screen.getByRole("heading", { name: "Learning overview" }),
    ).toBeInTheDocument();
  });

  it("displays all goal statistics", () => {
    render(<DashboardOverview overview={mockOverview} />);

    expect(screen.getByText("Total goals")).toBeInTheDocument();
    expect(screen.getByText("Completed goals")).toBeInTheDocument();
    expect(screen.getByText("In progress")).toBeInTheDocument();

    expect(screen.getByText("10")).toBeInTheDocument();
    expect(screen.getByText("4")).toBeInTheDocument();
    expect(screen.getByText("3")).toBeInTheDocument();
  });

  it("displays the planned goals count", () => {
    render(<DashboardOverview overview={mockOverview} />);

    expect(screen.getByText("3 planned")).toBeInTheDocument();
  });

  it("displays the overall completion percentage", () => {
    render(<DashboardOverview overview={mockOverview} />);

    expect(screen.getByText("40.0%")).toBeInTheDocument();
  });

  it("exposes completion progress accessibly", () => {
    render(<DashboardOverview overview={mockOverview} />);

    expect(screen.getByRole("progressbar")).toHaveAttribute(
      "aria-valuenow",
      "40",
    );
  });

  it("handles an empty learning overview", () => {
    const emptyOverview: LearningOverview = {
      total_goals: 0,
      completed_goals: 0,
      in_progress_goals: 0,
      planned_goals: 0,
      completion_percentage: 0,
    };

    render(<DashboardOverview overview={emptyOverview} />);

    expect(screen.getByText("0.0%")).toBeInTheDocument();
    expect(screen.getByRole("progressbar")).toHaveAttribute(
      "aria-valuenow",
      "0",
    );
  });
});
