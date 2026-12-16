import type { RecommendationFilters as Filters } from "../../types/recommendations";

interface RecommendationFiltersProps {
  filters: Filters;
  onChange: (filters: Filters) => void;
  onApply: () => void;
  onReset: () => void;
  loading: boolean;
}

function RecommendationFilters({
  filters,
  onChange,
  onApply,
  onReset,
  loading,
}: RecommendationFiltersProps) {
  return (
    <section
      className="recommendation-filters"
      aria-label="Recommendation filters"
    >
      <div className="recommendation-filter-heading">
        <div>
          <h2>Find your next opportunity</h2>
          <p>Refine recommendations based on your preferences.</p>
        </div>
        <button
          type="button"
          className="recommendation-reset-button"
          onClick={onReset}
          disabled={loading}
        >
          Reset filters
        </button>
      </div>

      <div className="recommendation-filter-grid">
        <div className="recommendation-filter-field">
          <label htmlFor="recommendation-location">Location</label>
          <input
            id="recommendation-location"
            type="text"
            value={filters.location ?? ""}
            onChange={(event) =>
              onChange({ ...filters, location: event.target.value })
            }
            placeholder="e.g. Berlin, Potsdam"
          />
        </div>

        <div className="recommendation-filter-field">
          <label htmlFor="recommendation-employment">Employment type</label>
          <input
            id="recommendation-employment"
            type="text"
            value={filters.employment_type ?? ""}
            onChange={(event) =>
              onChange({ ...filters, employment_type: event.target.value })
            }
            placeholder="e.g. Working Student"
          />
        </div>

        <div className="recommendation-filter-field">
          <label htmlFor="recommendation-min-match">
            Minimum match: {filters.min_match ?? 0}%
          </label>
          <input
            id="recommendation-min-match"
            type="range"
            min="0"
            max="100"
            step="5"
            value={filters.min_match ?? 0}
            onChange={(event) =>
              onChange({
                ...filters,
                min_match: Number(event.target.value),
              })
            }
          />
        </div>
      </div>

      <div className="recommendation-filter-actions">
        <button
          type="button"
          className="recommendation-apply-button"
          onClick={onApply}
          disabled={loading}
        >
          {loading ? "Updating..." : "Apply filters"}
        </button>
      </div>
    </section>
  );
}

export default RecommendationFilters;
