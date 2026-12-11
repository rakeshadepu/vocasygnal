import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import SkillProgress from "./SkillProgress";
import type { SkillLearningProgress } from "../../types/learningProgress";

const mockSkills: SkillLearningProgress[] = [
  {
    skill_id: "skill-1",
    skill_name: "Python",
    goal_status: "in_progress",
    estimated_hours: 40,
    completed_hours: 20,
    remaining_hours: 20,
    total_resources: 8,
    completed_resources: 4,
    completion_percentage: 50,
    total_milestones: 6,
    completed_milestones: 3,
    in_progress_milestones: 2,
    planned_milestones: 1,
    milestone_completion_percentage: 50,
  },
  {
    skill_id: "skill-2",
    skill_name: "SQL",
    goal_status: "completed",
    estimated_hours: 30,
    completed_hours: 30,
    remaining_hours: 0,
    total_resources: 5,
    completed_resources: 5,
    completion_percentage: 100,
    total_milestones: 4,
    completed_milestones: 4,
    in_progress_milestones: 0,
    planned_milestones: 0,
    milestone_completion_percentage: 100,
  },
];

describe("SkillProgress", () => {
  it("renders the skill progress heading and skill count", () => {
    render(<SkillProgress skills={mockSkills} />);

    expect(
      screen.getByRole("heading", { name: "Skill progress" }),
    ).toBeInTheDocument();

    expect(screen.getByText("2 skills")).toBeInTheDocument();
  });

  it("renders each skill name and status", () => {
    render(<SkillProgress skills={mockSkills} />);

    expect(screen.getByRole("heading", { name: "Python" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "SQL" })).toBeInTheDocument();

    expect(screen.getByText("in progress")).toBeInTheDocument();
    expect(screen.getByText("completed")).toBeInTheDocument();
  });

  it("displays skill completion percentages", () => {
    render(<SkillProgress skills={mockSkills} />);

    expect(screen.getByText("50.0%")).toBeInTheDocument();
    expect(screen.getByText("100.0%")).toBeInTheDocument();
  });

  it("displays learning hours, milestone and resource counts", () => {
    render(<SkillProgress skills={mockSkills} />);

    const pythonCard = screen
      .getByRole("heading", { name: "Python" })
      .closest("article");

    expect(pythonCard).not.toBeNull();

    if (!pythonCard) return;

    expect(within(pythonCard).getByText("20 / 40 hrs")).toBeInTheDocument();
    expect(
      within(pythonCard).getByText("3 / 6 milestones"),
    ).toBeInTheDocument();
    expect(within(pythonCard).getByText("4 / 8 resources")).toBeInTheDocument();
  });

  it("renders accessible progress indicators for each skill", () => {
    render(<SkillProgress skills={mockSkills} />);

    const progressBars = screen.getAllByRole("progressbar");

    expect(progressBars).toHaveLength(2);
    expect(progressBars[0]).toHaveAttribute("aria-valuenow", "50");
    expect(progressBars[1]).toHaveAttribute("aria-valuenow", "100");
  });

  it("shows an empty state when no skills exist", () => {
    render(<SkillProgress skills={[]} />);

    expect(screen.getByText("0 skills")).toBeInTheDocument();

    expect(
      screen.getByText(
        "No skill goals found. Create a learning goal to see progress here.",
      ),
    ).toBeInTheDocument();

    expect(screen.queryAllByRole("progressbar")).toHaveLength(0);
  });
});
