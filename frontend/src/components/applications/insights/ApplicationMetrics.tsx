import type { ApplicationInsights } from "../../../types/applicationInsights";

interface Props {
  insights: ApplicationInsights;
}

function formatRate(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

export default function ApplicationMetrics({ insights }: Props) {
  const metrics = [
    {
      label: "Total applications",
      value: insights.total_applications,
      detail: "All tracked applications",
    },
    {
      label: "Active applications",
      value: insights.active_applications,
      detail: "Excludes rejected and withdrawn",
    },
    {
      label: "Interviews",
      value: insights.interview_count,
      detail: "Currently in interview",
    },
    {
      label: "Offers",
      value: insights.offer_count,
      detail: "Currently at offer stage",
    },
    {
      label: "Rejected",
      value: insights.rejected_count,
      detail: "Applications marked rejected",
    },
    {
      label: "Overdue follow-ups",
      value: insights.overdue_follow_ups,
      detail: "Follow-up date has passed",
    },
    {
      label: "Upcoming follow-ups",
      value: insights.upcoming_follow_ups,
      detail: "Due within the next 7 days",
    },
  ];

  return (
    <section className="insights-metrics" aria-label="Application metrics">
      {metrics.map((metric) => (
        <article className="insights-metric-card" key={metric.label}>
          <span>{metric.label}</span>
          <strong>{metric.value}</strong>
          <small>{metric.detail}</small>
        </article>
      ))}

      <article className="insights-metric-card insights-rate-card">
        <span>Offer rate</span>
        <strong>{formatRate(insights.offer_rate)}</strong>
        <small>Based on {insights.offer_rate_denominator}</small>
      </article>

      <article className="insights-metric-card insights-rate-card">
        <span>Interview progression</span>
        <strong>{formatRate(insights.interview_progression_rate)}</strong>
        <small>Based on {insights.interview_progression_denominator}</small>
      </article>
    </section>
  );
}
