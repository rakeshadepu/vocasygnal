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
});
