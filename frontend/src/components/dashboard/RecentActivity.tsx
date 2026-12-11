import type { RecentLearningActivity } from "../../types/learningProgress";
import StatusBadge from "../common/StatusBadge";
import { formatDate } from "../../utils/formatters";

interface RecentActivityProps {
  activities: RecentLearningActivity[];
}

export default function RecentActivity({ activities }: RecentActivityProps) {
  return (
    <section className="panel activity-panel">
      <div className="section-heading">
        <div>
          <p className="eyebrow">KEEP THE MOMENTUM</p>
          <h2>Recent activity</h2>
        </div>
        <span className="count-pill">{activities.length} activities</span>
      </div>

      {activities.length === 0 ? (
        <p className="empty-text">No recent learning activity yet.</p>
      ) : (
        <div className="activity-list">
          {activities.map((activity, index) => (
            <article
              className="activity-item"
              key={`${activity.activity_type}-${activity.item_name}-${activity.updated_at}-${index}`}
            >
              <span className="activity-dot" />

              <div className="activity-content">
                <strong>{activity.item_name}</strong>
                <span>
                  {activity.activity_type.replace("learning_", "")}
                  {" · "}
                  <span className={`status ${activity.status}`}>
                    <StatusBadge status={activity.status} />
                  </span>
                </span>
              </div>

              <time dateTime={activity.updated_at}>
                {formatDate(activity.updated_at)}
              </time>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
