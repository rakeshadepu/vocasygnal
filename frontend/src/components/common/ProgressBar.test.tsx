import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import ProgressBar from "./ProgressBar";

describe("ProgressBar", () => {
  it("renders the progress value accessibly", () => {
    render(<ProgressBar value={65} label="Learning progress" />);

    expect(
      screen.getByRole("progressbar", {
        name: "Learning progress",
      }),
    ).toHaveAttribute("aria-valuenow", "65");
  });

  it("does not allow values above 100", () => {
    render(<ProgressBar value={120} />);

    expect(screen.getByRole("progressbar")).toHaveAttribute(
      "aria-valuenow",
      "100",
    );
  });

  it("does not allow negative values", () => {
    render(<ProgressBar value={-20} />);

    expect(screen.getByRole("progressbar")).toHaveAttribute(
      "aria-valuenow",
      "0",
    );
  });

  it("handles non-finite values safely", () => {
    render(<ProgressBar value={Number.NaN} />);

    expect(screen.getByRole("progressbar")).toHaveAttribute(
      "aria-valuenow",
      "0",
    );
  });
});
