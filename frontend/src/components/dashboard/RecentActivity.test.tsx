import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import RecentActivity from "./RecentActivity";
import type { RecentLearningActivity } from "../../types/learningProgress";

const mockActivities: RecentLearningActivity[] = [
  {
    activity_type: "learning_goal",
    item_name: "Learn Python",
    status: "completed",
    updated_at: "2026-12-10T10:00:00Z",
  },
  {
    activity_type: "learning_resource",
    item_name: "Python documentation",
    status: "in_progress",
    updated_at: "2026-12-09T10:00:00Z",
  },
  {
    activity_type: "learning_milestone",
    item_name: "Complete Python basics",
    status: "planned",
    updated_at: "2026-12-08T10:00:00Z",
  },
];

describe("RecentActivity", () => {
  it("renders the recent activity heading and count", () => {
    render(<RecentActivity activities={mockActivities} />);

    expect(
      screen.getByRole("heading", { name: "Recent activity" }),
    ).toBeInTheDocument();

    expect(screen.getByText("3 activities")).toBeInTheDocument();
  });

  it("renders all activity item names", () => {
    render(<RecentActivity activities={mockActivities} />);

    expect(screen.getByText("Learn Python")).toBeInTheDocument();
    expect(screen.getByText("Python documentation")).toBeInTheDocument();
    expect(screen.getByText("Complete Python basics")).toBeInTheDocument();
  });

  it("renders activity types and statuses", () => {
    render(<RecentActivity activities={mockActivities} />);

    expect(screen.getByText(/goal/)).toBeInTheDocument();
    expect(screen.getByText(/resource/)).toBeInTheDocument();
    expect(screen.getByText(/milestone/)).toBeInTheDocument();

    expect(screen.getByText("completed")).toBeInTheDocument();
    expect(screen.getByText("in progress")).toBeInTheDocument();
    expect(screen.getByText("planned")).toBeInTheDocument();
  });

  it("formats activity dates", () => {
    render(<RecentActivity activities={mockActivities} />);

    const activity = screen.getByText("Learn Python").closest("article");

    expect(activity).not.toBeNull();

    if (!activity) return;

    expect(within(activity).getByText("Dec 10, 2026")).toBeInTheDocument();
  });

  it("preserves the original timestamp in the time element", () => {
    render(<RecentActivity activities={mockActivities} />);

    const timeElement = screen.getByText("Dec 10, 2026");

    expect(timeElement.tagName).toBe("TIME");
    expect(timeElement).toHaveAttribute("datetime", "2026-12-10T10:00:00Z");
  });

  it("handles invalid dates safely", () => {
    const invalidActivity: RecentLearningActivity[] = [
      {
        activity_type: "learning_goal",
        item_name: "Invalid date test",
        status: "planned",
        updated_at: "invalid-date",
      },
    ];

    render(<RecentActivity activities={invalidActivity} />);

    expect(screen.getByText("Date unavailable")).toBeInTheDocument();
  });

  it("shows an empty state when there is no activity", () => {
    render(<RecentActivity activities={[]} />);

    expect(screen.getByText("0 activities")).toBeInTheDocument();
    expect(
      screen.getByText("No recent learning activity yet."),
    ).toBeInTheDocument();
  });
});
