import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import RecommendationAnalytics from "./RecommendationAnalytics";
import {
  getAllRecommendationFeedback,
  getRecommendationEvaluation,
} from "../../services/recommendationAnalyticsApi";

vi.mock("../../services/recommendationAnalyticsApi", () => ({
  getAllRecommendationFeedback: vi.fn(),
  getRecommendationEvaluation: vi.fn(),
}));

const mockEvaluation = {
  candidate_id: "candidate-123",
  k: 10,
  recommendations_evaluated: 10,
  relevant_feedback_count: 4,
  precision_at_k: 0.4,
  recall_at_k: 0.75,
  ndcg_at_k: 0.82,
};

const mockFeedback = [
  {
    id: "feedback-1",
    candidate_id: "candidate-123",
    job_id: "job-1",
    status: "saved" as const,
    created_at: "2026-12-01T10:00:00Z",
    updated_at: "2026-12-01T10:00:00Z",
  },
  {
    id: "feedback-2",
    candidate_id: "candidate-123",
    job_id: "job-2",
    status: "interested" as const,
    created_at: "2026-12-02T10:00:00Z",
    updated_at: "2026-12-02T10:00:00Z",
  },
  {
    id: "feedback-3",
    candidate_id: "candidate-123",
    job_id: "job-3",
    status: "applied" as const,
    created_at: "2026-12-03T10:00:00Z",
    updated_at: "2026-12-03T10:00:00Z",
  },
];

const mockGetEvaluation = vi.mocked(getRecommendationEvaluation);
const mockGetFeedback = vi.mocked(getAllRecommendationFeedback);

describe("RecommendationAnalytics", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockGetEvaluation.mockResolvedValue(mockEvaluation);
    mockGetFeedback.mockResolvedValue(mockFeedback);
  });

  it("loads and displays recommendation evaluation metrics", async () => {
    render(<RecommendationAnalytics candidateId="candidate-123" />);

    expect(screen.getByRole("status")).toHaveTextContent(
      "Loading recommendation analytics",
    );

    expect(await screen.findByText("40.0%")).toBeInTheDocument();
    expect(screen.getByText("75.0%")).toBeInTheDocument();
    expect(screen.getByText("82.0%")).toBeInTheDocument();

    expect(mockGetEvaluation).toHaveBeenCalledWith(
      "candidate-123",
      10,
      expect.any(AbortSignal),
    );
  });

  it("displays feedback activity counts", async () => {
    render(<RecommendationAnalytics candidateId="candidate-123" />);

    expect(
      await screen.findByText("Feedback distribution"),
    ).toBeInTheDocument();

    expect(screen.getByText("3 total")).toBeInTheDocument();
    expect(screen.getByText("Saved jobs")).toBeInTheDocument();
    expect(screen.getByText("Interested jobs")).toBeInTheDocument();
    expect(screen.getByText("Applied jobs")).toBeInTheDocument();
  });

  it("reloads evaluation when the selected K changes", async () => {
    render(<RecommendationAnalytics candidateId="candidate-123" />);

    await screen.findByText("40.0%");

    fireEvent.change(
      screen.getByRole("combobox", {
        name: "Number of recommendations to evaluate",
      }),
      { target: { value: "20" } },
    );

    await waitFor(() => {
      expect(mockGetEvaluation).toHaveBeenLastCalledWith(
        "candidate-123",
        20,
        expect.any(AbortSignal),
      );
    });
  });

  it("displays an empty feedback state", async () => {
    mockGetFeedback.mockResolvedValue([]);

    render(<RecommendationAnalytics candidateId="candidate-123" />);

    expect(
      await screen.findByText(
        /No recommendation feedback has been recorded yet/i,
      ),
    ).toBeInTheDocument();
  });

  it("displays an error and retries when requested", async () => {
    mockGetEvaluation
      .mockRejectedValueOnce(new Error("Evaluation service unavailable"))
      .mockResolvedValueOnce(mockEvaluation);

    render(<RecommendationAnalytics candidateId="candidate-123" />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Evaluation service unavailable",
    );

    fireEvent.click(screen.getByRole("button", { name: "Try again" }));

    expect(await screen.findByText("40.0%")).toBeInTheDocument();
    expect(mockGetEvaluation).toHaveBeenCalledTimes(2);
  });
});
