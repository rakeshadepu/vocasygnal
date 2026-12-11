import type { ResolvedTheme, ThemePreference } from "../../hooks/useTheme";

interface DashboardHeaderProps {
  preference: ThemePreference;
  resolvedTheme: ResolvedTheme;
  onPreferenceChange: (preference: ThemePreference) => void;
}

export default function DashboardHeader({
  preference,
  resolvedTheme,
  onPreferenceChange,
}: DashboardHeaderProps) {
  return (
    <header className="topbar">
      <a className="brand" href="/" aria-label="VocaSygnal home">
        <span className="brand-mark">V</span>
        <span>
          Voca<span>Sygnal</span>
        </span>
      </a>

      <div className="topbar-actions">
        <span className="topbar-label">CAREER INTELLIGENCE</span>

        <label className="theme-control">
          <span className="sr-only">Choose appearance</span>
          <select
            aria-label="Choose appearance"
            value={preference}
            onChange={(event) =>
              onPreferenceChange(event.target.value as ThemePreference)
            }
          >
            <option value="light">☀ Light</option>
            <option value="dark">☾ Dark</option>
            <option value="system">System</option>
          </select>
        </label>

        <span className="sr-only" aria-live="polite">
          Current appearance: {resolvedTheme}
        </span>
      </div>
    </header>
  );
}
