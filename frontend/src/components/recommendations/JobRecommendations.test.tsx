import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import JobRecommendations from "./JobRecommendations";
import {
  getCandidateRecommendations,
  getRecommendationExplanation,
  getRecommendationFeedback,
  setRecommendationFeedback,
} from "../../services/recommendationsApi";
import type {
  CandidateRecommendationsResponse,
  RecommendationExplanation,
  RecommendationFeedbackListResponse,
} from "../../types/recommendations";

vi.mock("../../services/recommendationsApi", () => ({
  getCandidateRecommendations: vi.fn(),
  getRecommendationExplanation: vi.fn(),
  getRecommendationFeedback: vi.fn(),
  setRecommendationFeedback: vi.fn(),
  deleteRecommendationFeedback: vi.fn(),
}));

const jobId = "job-123";
const candidateId = "candidate-123";

const mockRecommendations: CandidateRecommendationsResponse = {
  candidate_id: candidateId,
  candidate_skills: ["Python", "SQL", "React"],
  total: 1,
  page: 1,
  page_size: 10,
  total_pages: 1,
  items: [
    {
      job: {
        id: jobId,
        company_id: "company-123",
        title: "Working Student Data Analyst",
        description: "Analyse datasets and build useful reports.",
        location: "Berlin",
        employment_type: "Working Student",
        source: "LinkedIn",
        external_id: "external-123",
        source_url: "https://example.com/jobs/123",
        posted_at: "2026-12-10T10:00:00Z",
        created_at: "2026-12-10T10:00:00Z",
      },
      match_percentage: 85,
      personalization_score: 90,
      personalization_reason: "Strong alignment with your profile.",
      matched_skills: ["Python", "SQL"],
      missing_skills: ["Power BI"],
      skill_score_breakdown: [],
    },
  ],
};

const mockFeedback: RecommendationFeedbackListResponse = {
  items: [],
  total: 0,
  page: 1,
  page_size: 100,
};

const mockExplanation: RecommendationExplanation = {
  candidate_id: candidateId,
  job: mockRecommendations.items[0].job,
  match_percentage: 85,
  personalization_score: 90,
  summary: "Your Python and SQL skills match this position.",
  matched_skills: ["Python", "SQL"],
  missing_skills: ["Power BI"],
  skill_score_breakdown: [
    {
      skill_name: "Python",
      matched: true,
      proficiency: "advanced",
      years_experience: 2,
      proficiency_score: 90,
      experience_score: 80,
      requirement_weight: 1,
      contribution_percentage: 65,
    },
  ],
  scoring_method: "Weighted skill matching",
  personalization: {
    feedback_status: null,
    feedback_boost: 0,
    base_match_score: 85,
    final_personalization_score: 90,
    reason: "Your skills strongly match the role.",
    excluded_from_recommendations: false,
    exclusion_reason: null,
  },
};

const mockedGetRecommendations = vi.mocked(getCandidateRecommendations);
const mockedGetFeedback = vi.mocked(getRecommendationFeedback);
const mockedGetExplanation = vi.mocked(getRecommendationExplanation);
const mockedSetFeedback = vi.mocked(setRecommendationFeedback);

describe("JobRecommendations", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    mockedGetRecommendations.mockResolvedValue(mockRecommendations);
    mockedGetFeedback.mockResolvedValue(mockFeedback);
    mockedGetExplanation.mockResolvedValue(mockExplanation);
    mockedSetFeedback.mockResolvedValue({
      id: "feedback-123",
      candidate_id: candidateId,
      job_id: jobId,
      status: "saved",
      created_at: "2026-12-10T10:00:00Z",
      updated_at: "2026-12-10T10:00:00Z",
    });
  });

  it("loads and displays personalized recommendations", async () => {
    render(<JobRecommendations candidateId={candidateId} />);

    expect(screen.getByRole("status")).toHaveTextContent(
      "Finding opportunities",
    );

    expect(
      await screen.findByRole("heading", {
        name: "Working Student Data Analyst",
      }),
    ).toBeInTheDocument();

    expect(screen.getByText("85%")).toBeInTheDocument();
    expect(screen.getByText("90%")).toBeInTheDocument();
    expect(screen.getByText("Python")).toBeInTheDocument();
    expect(screen.getByText("SQL")).toBeInTheDocument();
    expect(screen.getByText("Power BI")).toBeInTheDocument();

    expect(mockedGetRecommendations).toHaveBeenCalledWith(
      candidateId,
      expect.objectContaining({
        page: 1,
        page_size: 10,
      }),
      expect.any(AbortSignal),
    );
  });

  it("loads feedback independently of recommendations", async () => {
    mockedGetFeedback.mockRejectedValue(new Error("Feedback unavailable"));

    render(<JobRecommendations candidateId={candidateId} />);

    expect(
      await screen.findByRole("heading", {
        name: "Working Student Data Analyst",
      }),
    ).toBeInTheDocument();

    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("applies location, employment type and minimum match filters", async () => {
    render(<JobRecommendations candidateId={candidateId} />);

    await screen.findByRole("heading", {
      name: "Working Student Data Analyst",
    });

    fireEvent.change(screen.getByLabelText("Location"), {
      target: { value: "Potsdam" },
    });

    fireEvent.change(screen.getByLabelText("Employment type"), {
      target: { value: "Working Student" },
    });

    fireEvent.change(screen.getByLabelText(/Minimum match/), {
      target: { value: "70" },
    });

    fireEvent.click(screen.getByRole("button", { name: "Apply filters" }));

    await waitFor(() => {
      expect(mockedGetRecommendations).toHaveBeenLastCalledWith(
        candidateId,
        expect.objectContaining({
          location: "Potsdam",
          employment_type: "Working Student",
          min_match: 70,
          page: 1,
          page_size: 10,
        }),
        expect.any(AbortSignal),
      );
    });
  });

  it("resets recommendation filters", async () => {
    render(<JobRecommendations candidateId={candidateId} />);

    await screen.findByRole("heading", {
      name: "Working Student Data Analyst",
    });

    fireEvent.change(screen.getByLabelText("Location"), {
      target: { value: "Berlin" },
    });

    fireEvent.click(screen.getByRole("button", { name: "Reset filters" }));

    await waitFor(() => {
      expect(mockedGetRecommendations).toHaveBeenLastCalledWith(
        candidateId,
        expect.objectContaining({
          location: "",
          employment_type: "",
          min_match: 0,
          page: 1,
          page_size: 10,
        }),
        expect.any(AbortSignal),
      );
    });
  });

  it("shows an empty state when no jobs match", async () => {
    mockedGetRecommendations.mockResolvedValue({
      ...mockRecommendations,
      total: 0,
      total_pages: 0,
      items: [],
    });

    render(<JobRecommendations candidateId={candidateId} />);

    expect(
      await screen.findByRole("heading", { name: "No matching jobs found" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Clear filters" }),
    ).toBeInTheDocument();
  });

  it("shows an error and allows retrying when recommendations fail", async () => {
    mockedGetRecommendations
      .mockRejectedValueOnce(new Error("Server unavailable"))
      .mockResolvedValueOnce(mockRecommendations);

    render(<JobRecommendations candidateId={candidateId} />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Server unavailable",
    );

    fireEvent.click(screen.getByRole("button", { name: "Try again" }));

    expect(
      await screen.findByRole("heading", {
        name: "Working Student Data Analyst",
      }),
    ).toBeInTheDocument();

    expect(mockedGetRecommendations).toHaveBeenCalledTimes(2);
  });

  it("shows a helpful message when the candidate has no skills", async () => {
    mockedGetRecommendations.mockRejectedValue(
      new Error(
        "Candidate has no skills. Add skills before requesting recommendations.",
      ),
    );

    render(<JobRecommendations candidateId={candidateId} />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Add skills to your candidate profile before requesting personalized recommendations.",
    );
  });

  it("loads and displays a recommendation explanation", async () => {
    render(<JobRecommendations candidateId={candidateId} />);

    await screen.findByRole("heading", {
      name: "Working Student Data Analyst",
    });

    fireEvent.click(screen.getByRole("button", { name: "View explanation" }));

    expect(
      await screen.findByText(
        "Your Python and SQL skills match this position.",
      ),
    ).toBeInTheDocument();

    expect(screen.getByText("Weighted skill matching")).toBeInTheDocument();

    expect(mockedGetExplanation).toHaveBeenCalledWith(
      candidateId,
      jobId,
      expect.any(AbortSignal),
    );
  });

  it("saves feedback and refreshes recommendations", async () => {
    mockedGetFeedback.mockResolvedValue({
      ...mockFeedback,
      items: [
        {
          id: "feedback-123",
          candidate_id: candidateId,
          job_id: jobId,
          status: "saved",
          created_at: "2026-12-10T10:00:00Z",
          updated_at: "2026-12-10T10:00:00Z",
        },
      ],
      total: 1,
    });

    render(<JobRecommendations candidateId={candidateId} />);

    await screen.findByRole("heading", {
      name: "Working Student Data Analyst",
    });

    fireEvent.click(screen.getByRole("button", { name: "Save" }));

    await waitFor(() => {
      expect(mockedSetFeedback).toHaveBeenCalledWith(
        candidateId,
        jobId,
        "saved",
      );
    });

    await waitFor(() => {
      expect(mockedGetRecommendations).toHaveBeenCalledTimes(2);
    });

    expect(await screen.findByRole("button", { name: "Save" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
  });
    
  it("shows an error when saving feedback fails", async () => {
    mockedSetFeedback.mockRejectedValue(new Error("Could not save feedback"));

    render(<JobRecommendations candidateId={candidateId} />);

    await screen.findByRole("heading", {
      name: "Working Student Data Analyst",
    });

    fireEvent.click(screen.getByRole("button", { name: "Interested" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Could not save feedback",
    );
  });

  it("loads the next recommendation page", async () => {
    mockedGetRecommendations.mockImplementation(
      async (_candidateId, filters) => ({
        ...mockRecommendations,
        total: 15,
        page: filters?.page ?? 1,
        total_pages: 2,
      }),
    );

    render(<JobRecommendations candidateId={candidateId} />);

    expect(await screen.findByText("Page 1 of 2")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Next" }));

    await waitFor(() => {
      expect(mockedGetRecommendations).toHaveBeenLastCalledWith(
        candidateId,
        expect.objectContaining({
          page: 2,
          page_size: 10,
        }),
        expect.any(AbortSignal),
      );
    });

    expect(await screen.findByText("Page 2 of 2")).toBeInTheDocument();
  });
    
  it("does not allow moving to the previous page from page one", async () => {
    mockedGetRecommendations.mockResolvedValue({
      ...mockRecommendations,
      total: 15,
      total_pages: 2,
    });

    render(<JobRecommendations candidateId={candidateId} />);

    await screen.findByText("Page 1 of 2");

    expect(screen.getByRole("button", { name: "Previous" })).toBeDisabled();
  });
});
