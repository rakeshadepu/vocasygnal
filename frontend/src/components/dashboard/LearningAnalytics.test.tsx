import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import LearningAnalytics from "./LearningAnalytics";
import type {
  LearningHours,
  LearningMilestoneAnalytics,
  LearningMilestoneHours,
} from "../../types/learningProgress";

const mockHours: LearningHours = {
  total_estimated_hours: 100,
  completed_hours: 40,
  remaining_hours: 60,
};

const mockMilestones: LearningMilestoneAnalytics = {
  total_milestones: 10,
  completed_milestones: 4,
  in_progress_milestones: 3,
  planned_milestones: 3,
  completion_percentage: 40,
};

const mockMilestoneHours: LearningMilestoneHours = {
  total_estimated_hours: 50,
  completed_hours: 20,
  remaining_hours: 30,
  completion_percentage: 40,
};

describe("LearningAnalytics", () => {
  it("renders both analytics sections", () => {
    render(
      <LearningAnalytics
        hours={mockHours}
        milestones={mockMilestones}
        milestoneHours={mockMilestoneHours}
      />,
    );

    expect(
      screen.getByRole("heading", { name: "Learning hours" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("heading", { name: "Milestone progress" }),
    ).toBeInTheDocument();
  });

  it("displays completed and total learning hours", () => {
    render(
      <LearningAnalytics
        hours={mockHours}
        milestones={mockMilestones}
        milestoneHours={mockMilestoneHours}
      />,
    );

    expect(screen.getByText("40")).toBeInTheDocument();
    expect(screen.getByText("of 100 hours completed")).toBeInTheDocument();
    expect(screen.getByText("60 hrs")).toBeInTheDocument();
  });

  it("calculates learning hours progress correctly", () => {
    render(
      <LearningAnalytics
        hours={mockHours}
        milestones={mockMilestones}
        milestoneHours={mockMilestoneHours}
      />,
    );

    const progressBars = screen.getAllByRole("progressbar");

    expect(progressBars[0]).toHaveAttribute("aria-valuenow", "40");
  });

  it("displays milestone completion and remaining milestones", () => {
    render(
      <LearningAnalytics
        hours={mockHours}
        milestones={mockMilestones}
        milestoneHours={mockMilestoneHours}
      />,
    );

    const milestonePanel = screen
      .getByRole("heading", { name: "Milestone progress" })
      .closest("article");

    expect(milestonePanel).not.toBeNull();

    if (!milestonePanel) return;

    expect(within(milestonePanel).getByText("40.0%")).toBeInTheDocument();
    expect(
      within(milestonePanel).getByText("4 of 10 completed"),
    ).toBeInTheDocument();
    expect(within(milestonePanel).getByText("6 left")).toBeInTheDocument();
  });

  it("displays milestone hours correctly", () => {
    render(
      <LearningAnalytics
        hours={mockHours}
        milestones={mockMilestones}
        milestoneHours={mockMilestoneHours}
      />,
    );

    expect(screen.getByText("20 / 50 hrs")).toBeInTheDocument();
  });

  it("handles zero estimated learning hours safely", () => {
    const emptyHours: LearningHours = {
      total_estimated_hours: 0,
      completed_hours: 0,
      remaining_hours: 0,
    };

    render(
      <LearningAnalytics
        hours={emptyHours}
        milestones={mockMilestones}
        milestoneHours={mockMilestoneHours}
      />,
    );

    const progressBars = screen.getAllByRole("progressbar");

    expect(progressBars[0]).toHaveAttribute("aria-valuenow", "0");
  });

  it("handles zero milestones safely", () => {
    const emptyMilestones: LearningMilestoneAnalytics = {
      total_milestones: 0,
      completed_milestones: 0,
      in_progress_milestones: 0,
      planned_milestones: 0,
      completion_percentage: 0,
    };

    render(
      <LearningAnalytics
        hours={mockHours}
        milestones={emptyMilestones}
        milestoneHours={mockMilestoneHours}
      />,
    );

    expect(screen.getByText("0.0%")).toBeInTheDocument();
    expect(screen.getByText("0 of 0 completed")).toBeInTheDocument();
    expect(screen.getByText("0 left")).toBeInTheDocument();
  });
});
