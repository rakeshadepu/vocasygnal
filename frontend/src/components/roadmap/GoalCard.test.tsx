import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import GoalCard from "./GoalCard";
import type { LearningGoal } from "../../types/learningRoadmap";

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
  total_milestones: 4,
  completed_milestones: 2,
  milestone_completion_percentage: 50,
  prerequisites: ["Programming basics"],
  missing_prerequisites: [],
  is_ready: true,
  is_blocked: false,
};

describe("GoalCard", () => {
  it("renders the goal information", () => {
    render(
      <GoalCard
        goal={goal}
        updating={false}
        onStatusChange={vi.fn()}
        onManage={vi.fn()}
      />,
    );

    expect(screen.getByRole("heading", { name: "Python" })).toBeInTheDocument();
    expect(screen.getByText(/foundation/i)).toBeInTheDocument();
    expect(screen.getByText(/20 estimated hours/i)).toBeInTheDocument();
  });

  it("displays milestone progress", () => {
    render(
      <GoalCard
        goal={goal}
        updating={false}
        onStatusChange={vi.fn()}
        onManage={vi.fn()}
      />,
    );

    const progressBar = screen.getByRole("progressbar", {
      name: "Python milestone progress",
    });

    expect(progressBar).toHaveAttribute("aria-valuenow", "50");
    expect(screen.getByText("Milestone progress")).toBeInTheDocument();

    expect(
      screen.getByText((_, element) => {
        return (
          element?.tagName.toLowerCase() === "strong" &&
          element.textContent?.includes("2") === true &&
          element.textContent?.includes("4") === true &&
          element.textContent?.includes("completed") === true
        );
      }),
    ).toBeInTheDocument();
  });

  it("calls onStatusChange when the status is changed", () => {
    const onStatusChange = vi.fn();

    render(
      <GoalCard
        goal={goal}
        updating={false}
        onStatusChange={onStatusChange}
        onManage={vi.fn()}
      />,
    );

    fireEvent.change(screen.getByRole("combobox"), {
      target: { value: "in_progress" },
    });

    expect(onStatusChange).toHaveBeenCalledWith("goal-123", "in_progress");
  });

  it("calls onManage when the management button is clicked", () => {
    const onManage = vi.fn();

    render(
      <GoalCard
        goal={goal}
        updating={false}
        onStatusChange={vi.fn()}
        onManage={onManage}
      />,
    );

    fireEvent.click(
      screen.getByRole("button", { name: /manage milestones & resources/i }),
    );

    expect(onManage).toHaveBeenCalledWith(goal);
  });

  it("disables status changes while updating", () => {
    render(
      <GoalCard
        goal={goal}
        updating={true}
        onStatusChange={vi.fn()}
        onManage={vi.fn()}
      />,
    );

    expect(screen.getByRole("combobox")).toBeDisabled();
  });

  it("prevents completing a goal before all milestones are completed", () => {
    render(
      <GoalCard
        goal={goal}
        updating={false}
        onStatusChange={vi.fn()}
        onManage={vi.fn()}
      />,
    );

    expect(screen.getByRole("option", { name: /completed/i })).toBeDisabled();
  });

  it("shows blocked prerequisites when the goal is blocked", () => {
    const blockedGoal = {
      ...goal,
      is_blocked: true,
      missing_prerequisites: ["SQL", "Statistics"],
    };

    render(
      <GoalCard
        goal={blockedGoal}
        updating={false}
        onStatusChange={vi.fn()}
        onManage={vi.fn()}
      />,
    );

    expect(screen.getByText(/sql/i)).toBeInTheDocument();
    expect(screen.getByText(/statistics/i)).toBeInTheDocument();
  });
});
