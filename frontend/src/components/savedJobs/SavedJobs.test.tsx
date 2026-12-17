import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { SavedJobs } from "./SavedJobs";
import {
  deleteRecommendationFeedback,
  getRecommendationFeedback,
  setRecommendationFeedback,
} from "../../services/recommendationsApi";
import { getCompany, getJob } from "../../services/jobsApi";

vi.mock("../../services/recommendationsApi", () => ({
  deleteRecommendationFeedback: vi.fn(),
  getRecommendationFeedback: vi.fn(),
  setRecommendationFeedback: vi.fn(),
}));

vi.mock("../../services/jobsApi", () => ({
  getCompany: vi.fn(),
  getJob: vi.fn(),
}));

const candidateId = "candidate-123";

const feedback = {
  id: "feedback-123",
  candidate_id: candidateId,
  job_id: "job-123",
  status: "saved" as const,
  created_at: "2026-12-10T10:00:00Z",
  updated_at: "2026-12-11T10:00:00Z",
};

const job = {
  id: "job-123",
  company_id: "company-123",
  title: "Python Developer",
  description: "Develop backend applications.",
  location: "Berlin",
  employment_type: "Working Student",
  source: "LinkedIn",
  external_id: "external-123",
  source_url: "https://example.com/job",
  posted_at: "2026-12-10T10:00:00Z",
  created_at: "2026-12-10T10:00:00Z",
};

const company = {
  id: "company-123",
  name: "Example Technologies",
  website: "https://example.com",
  industry: "Software",
  created_at: "2026-12-10T10:00:00Z",
};

function mockSavedJobs() {
  vi.mocked(getRecommendationFeedback).mockResolvedValue({
    items: [feedback],
    total: 1,
    page: 1,
    page_size: 100,
  });
  vi.mocked(getJob).mockResolvedValue(job);
  vi.mocked(getCompany).mockResolvedValue(company);
}

describe("SavedJobs", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("displays saved jobs", async () => {
    mockSavedJobs();

    render(<SavedJobs candidateId={candidateId} />);

    expect(await screen.findByText("Python Developer")).toBeInTheDocument();
    expect(screen.getByText("Example Technologies")).toBeInTheDocument();
    expect(screen.getByText("Berlin")).toBeInTheDocument();
    expect(screen.getByText("Working Student")).toBeInTheDocument();
  });

  it("displays an empty state when no jobs are saved", async () => {
    vi.mocked(getRecommendationFeedback).mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 100,
    });

    render(<SavedJobs candidateId={candidateId} />);

    expect(await screen.findByText("No saved jobs yet")).toBeInTheDocument();
  });

  it("filters out feedback that is not saved", async () => {
    vi.mocked(getRecommendationFeedback).mockResolvedValue({
      items: [{ ...feedback, status: "interested" }],
      total: 1,
      page: 1,
      page_size: 100,
    });

    render(<SavedJobs candidateId={candidateId} />);

    expect(await screen.findByText("No saved jobs yet")).toBeInTheDocument();
    expect(getJob).not.toHaveBeenCalled();
  });

  it("removes a saved job after confirmation", async () => {
    mockSavedJobs();
    vi.mocked(deleteRecommendationFeedback).mockResolvedValue(undefined);

    render(<SavedJobs candidateId={candidateId} />);

    await screen.findByText("Python Developer");
    fireEvent.click(screen.getByRole("button", { name: "Remove" }));
    fireEvent.click(screen.getByRole("button", { name: "Confirm remove" }));

    await waitFor(() => {
      expect(deleteRecommendationFeedback).toHaveBeenCalledWith(
        candidateId,
        "job-123",
      );
    });

    expect(await screen.findByText("No saved jobs yet")).toBeInTheDocument();
  });

  it("marks a saved job as interested", async () => {
    mockSavedJobs();
    vi.mocked(setRecommendationFeedback).mockResolvedValue(feedback);

    render(<SavedJobs candidateId={candidateId} />);

    await screen.findByText("Python Developer");
    fireEvent.click(screen.getByRole("button", { name: "Mark interested" }));

    await waitFor(() => {
      expect(setRecommendationFeedback).toHaveBeenCalledWith(
        candidateId,
        "job-123",
        "interested",
      );
    });

    expect(await screen.findByText("No saved jobs yet")).toBeInTheDocument();
  });

  it("marks a saved job as applied", async () => {
    mockSavedJobs();
    vi.mocked(setRecommendationFeedback).mockResolvedValue(feedback);

    render(<SavedJobs candidateId={candidateId} />);

    await screen.findByText("Python Developer");
    fireEvent.click(screen.getByRole("button", { name: "Mark applied" }));

    await waitFor(() => {
      expect(setRecommendationFeedback).toHaveBeenCalledWith(
        candidateId,
        "job-123",
        "applied",
      );
    });

    expect(await screen.findByText("No saved jobs yet")).toBeInTheDocument();
  });

  it("displays an error when loading fails", async () => {
    vi.mocked(getRecommendationFeedback).mockRejectedValue(
      new Error("Unable to load feedback"),
    );

    render(<SavedJobs candidateId={candidateId} />);

    expect(
      await screen.findByText("Unable to load feedback"),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Try again" }),
    ).toBeInTheDocument();
  });

  it("opens the original job link safely", async () => {
    mockSavedJobs();

    render(<SavedJobs candidateId={candidateId} />);

    const link = await screen.findByRole("link", {
      name: /view original job/i,
    });

    expect(link).toHaveAttribute("href", "https://example.com/job");
    expect(link).toHaveAttribute("target", "_blank");
    expect(link).toHaveAttribute("rel", "noopener noreferrer");
  });

  it("allows selecting two saved jobs for comparison", async () => {
    const secondFeedback = {
      ...feedback,
      id: "feedback-456",
      job_id: "job-456",
    };

    const secondJob = {
      ...job,
      id: "job-456",
      title: "Frontend Developer",
      location: "Potsdam",
      company_id: "company-456",
    };

    const secondCompany = {
      ...company,
      id: "company-456",
      name: "Frontend Solutions",
    };

    vi.mocked(getRecommendationFeedback).mockResolvedValue({
      items: [feedback, secondFeedback],
      total: 2,
      page: 1,
      page_size: 100,
    });

    vi.mocked(getJob).mockImplementation(async (id) =>
      id === "job-456" ? secondJob : job,
    );

    vi.mocked(getCompany).mockImplementation(async (id) =>
      id === "company-456" ? secondCompany : company,
    );

    render(<SavedJobs candidateId={candidateId} />);

    await screen.findByText("Python Developer");

    fireEvent.click(
      screen.getByRole("checkbox", {
        name: "Select Python Developer for comparison",
      }),
    );

    fireEvent.click(
      screen.getByRole("checkbox", {
        name: "Select Frontend Developer for comparison",
      }),
    );

    expect(screen.getByText("2 / 3 selected")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Compare jobs" }));

    expect(
      screen.getByRole("heading", { name: "Job comparison" }),
    ).toBeInTheDocument();
    expect(screen.getAllByText("Frontend Solutions").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Example Technologies").length).toBeGreaterThan(0);
    expect(screen.getByText("Employment type")).toBeInTheDocument();
  });

  it("does not allow selecting more than three jobs", async () => {
    const feedbackItems = ["job-123", "job-456", "job-789", "job-999"].map(
      (jobId, index) => ({
        ...feedback,
        id: `feedback-${index}`,
        job_id: jobId,
      }),
    );

    vi.mocked(getRecommendationFeedback).mockResolvedValue({
      items: feedbackItems,
      total: 4,
      page: 1,
      page_size: 100,
    });

    vi.mocked(getJob).mockImplementation(async (id) => ({
      ...job,
      id,
      title: `Developer ${id}`,
    }));

    vi.mocked(getCompany).mockResolvedValue(company);

    render(<SavedJobs candidateId={candidateId} />);

    await screen.findByText("Developer job-123");

    for (const id of ["job-123", "job-456", "job-789"]) {
      fireEvent.click(
        screen.getByRole("checkbox", {
          name: `Select Developer ${id} for comparison`,
        }),
      );
    }

    fireEvent.click(
      screen.getByRole("checkbox", {
        name: "Select Developer job-999 for comparison",
      }),
    );

    expect(screen.getByText("3 / 3 selected")).toBeInTheDocument();
    expect(
      screen.getByText("You can compare up to 3 jobs at a time."),
    ).toBeInTheDocument();
  });

  it("removes a job from comparison without deleting the saved job", async () => {
    const secondFeedback = {
      ...feedback,
      id: "feedback-456",
      job_id: "job-456",
    };

    vi.mocked(getRecommendationFeedback).mockResolvedValue({
      items: [feedback, secondFeedback],
      total: 2,
      page: 1,
      page_size: 100,
    });

    vi.mocked(getJob).mockImplementation(async (id) => ({
      ...job,
      id,
      title: id === "job-456" ? "Frontend Developer" : "Python Developer",
    }));

    vi.mocked(getCompany).mockResolvedValue(company);

    render(<SavedJobs candidateId={candidateId} />);

    await screen.findByText("Python Developer");

    fireEvent.click(
      screen.getByRole("checkbox", {
        name: "Select Python Developer for comparison",
      }),
    );

    fireEvent.click(
      screen.getByRole("checkbox", {
        name: "Select Frontend Developer for comparison",
      }),
    );

    fireEvent.click(screen.getByRole("button", { name: "Compare jobs" }));

    fireEvent.click(
      screen.getByRole("button", {
        name: "Remove Python Developer from comparison",
      }),
    );

    expect(deleteRecommendationFeedback).not.toHaveBeenCalled();
    expect(screen.getByText("Python Developer")).toBeInTheDocument();
    expect(screen.getByText("Frontend Developer")).toBeInTheDocument();
  });
});
