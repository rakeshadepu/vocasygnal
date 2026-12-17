import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import InterviewWorkspace from "./InterviewWorkspace";

vi.mock("../../../services/jobApplicationsApi", () => ({
  getApplications: vi.fn(),
}));

vi.mock("../../../services/interviewAssessmentsApi", () => ({
  getUpcomingInterviewAssessments: vi.fn(),
  getInterviews: vi.fn(),
  getAssessments: vi.fn(),
  createInterview: vi.fn(),
  updateInterview: vi.fn(),
  deleteInterview: vi.fn(),
  createAssessment: vi.fn(),
  updateAssessment: vi.fn(),
  deleteAssessment: vi.fn(),
}));

import { getApplications } from "../../../services/jobApplicationsApi";
import {
  getAssessments,
  getInterviews,
  getUpcomingInterviewAssessments,
} from "../../../services/interviewAssessmentsApi";

const application = {
  id: "application-001",
  candidate_id: "candidate-001",
  job_id: "job-001",
  status: "interview" as const,
  application_date: "2026-12-01",
  follow_up_date: null,
  notes: null,
  created_at: "2026-12-01T10:00:00Z",
  updated_at: "2026-12-01T10:00:00Z",
  job: {
    id: "job-001",
    title: "Data Scientist",
    location: "Berlin",
    employment_type: "Working student",
    source_url: null,
    company: {
      id: "company-001",
      name: "Example Company",
      website: null,
      industry: "Technology",
    },
  },
};

const upcoming = {
  interviews: [],
  assessments: [],
};

describe("InterviewWorkspace", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    vi.mocked(getApplications).mockResolvedValue({
      items: [application],
      total: 1,
      page: 1,
      page_size: 100,
      total_pages: 1,
    });

    vi.mocked(getUpcomingInterviewAssessments).mockResolvedValue(upcoming);

    vi.mocked(getInterviews).mockResolvedValue({
      items: [],
      total: 0,
    });

    vi.mocked(getAssessments).mockResolvedValue({
      items: [],
      total: 0,
    });
  });

  it("loads the candidate's application and displays the workspace", async () => {
    render(<InterviewWorkspace candidateId="candidate-001" />);

    expect(
      await screen.findByRole("heading", {
        name: "Interview & assessment workspace",
      }),
    ).toBeInTheDocument();

    expect(screen.getByText("Data Scientist")).toBeInTheDocument();
    expect(screen.getByText("Example Company")).toBeInTheDocument();

    expect(getApplications).toHaveBeenCalledWith(
      "candidate-001",
      expect.objectContaining({ page: 1, page_size: 100 }),
      expect.any(AbortSignal),
    );
  });

  it("loads interview and assessment records for the selected application", async () => {
    render(<InterviewWorkspace candidateId="candidate-001" />);

    await waitFor(() => {
      expect(getInterviews).toHaveBeenCalledWith(
        "candidate-001",
        "application-001",
        expect.any(AbortSignal),
      );

      expect(getAssessments).toHaveBeenCalledWith(
        "candidate-001",
        "application-001",
        expect.any(AbortSignal),
      );
    });
  });

  it("switches between interview and assessment tabs", async () => {
    render(<InterviewWorkspace candidateId="candidate-001" />);

    await screen.findByRole("heading", {
      name: "Interview & assessment workspace",
    });

    fireEvent.click(
      screen.getByRole("tab", { name: /technical assessments/i }),
    );

    expect(
      screen.getByRole("tab", { name: /technical assessments/i }),
    ).toHaveAttribute("aria-selected", "true");

    expect(
      await screen.findByRole("heading", {
        name: "No technical assessments yet",
      }),
    ).toBeInTheDocument();
  });

  it("opens the interview creation form", async () => {
    render(<InterviewWorkspace candidateId="candidate-001" />);

    await screen.findByRole("heading", {
      name: "Interview & assessment workspace",
    });

    fireEvent.click(screen.getByRole("button", { name: "+ Add interview" }));

    expect(
      screen.getByRole("dialog", { name: /add interview round/i }),
    ).toBeInTheDocument();

    expect(screen.getByLabelText("Interview title")).toBeInTheDocument();
  });

  it("opens the assessment creation form", async () => {
    render(<InterviewWorkspace candidateId="candidate-001" />);

    await screen.findByRole("heading", {
      name: "Interview & assessment workspace",
    });

    fireEvent.click(
      screen.getByRole("tab", { name: /technical assessments/i }),
    );

    fireEvent.click(screen.getByRole("button", { name: "+ Add assessment" }));

    expect(
      screen.getByRole("dialog", { name: /add technical assessment/i }),
    ).toBeInTheDocument();

    expect(screen.getByLabelText("Assessment title")).toBeInTheDocument();
    expect(screen.getByLabelText("Assigned at")).toBeInTheDocument();
  });

  it("shows a helpful empty state when no applications exist", async () => {
    vi.mocked(getApplications).mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 100,
      total_pages: 0,
    });

    render(<InterviewWorkspace candidateId="candidate-001" />);

    expect(
      await screen.findByRole("heading", { name: "No job applications yet" }),
    ).toBeInTheDocument();
  });

  it("displays an API error when the workspace cannot load", async () => {
    vi.mocked(getApplications).mockRejectedValue(
      new Error("Candidate not found"),
    );

    render(<InterviewWorkspace candidateId="candidate-001" />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Candidate not found",
    );
  });
});
