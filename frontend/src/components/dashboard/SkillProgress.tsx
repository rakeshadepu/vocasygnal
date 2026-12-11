import type { SkillLearningProgress } from "../../types/learningProgress";
import ProgressBar from "../common/ProgressBar";
import StatusBadge from "../common/StatusBadge";
import { formatPercentage } from "../../utils/formatters";

interface SkillProgressProps {
  skills: SkillLearningProgress[];
}

export default function SkillProgress({ skills }: SkillProgressProps) {
  return (
    <section className="panel skill-panel">
      <div className="section-heading">
        <div>
          <p className="eyebrow">YOUR DEVELOPMENT PLAN</p>
          <h2>Skill progress</h2>
        </div>
        <span className="count-pill">{skills.length} skills</span>
      </div>

      {skills.length === 0 ? (
        <p className="empty-text">
          No skill goals found. Create a learning goal to see progress here.
        </p>
      ) : (
        <div className="skill-list">
          {skills.map((skill) => (
            <article className="skill-item" key={skill.skill_id}>
              <div className="skill-main">
                <div>
                  <h3>{skill.skill_name}</h3>
                  <span className={`status ${skill.goal_status}`}>
                    <StatusBadge status={skill.goal_status} />
                  </span>
                </div>
                <strong>{formatPercentage(skill.completion_percentage)}</strong>
              </div>

              <ProgressBar value={skill.completion_percentage} />

              <div className="skill-meta">
                <span>
                  {skill.completed_hours} / {skill.estimated_hours} hrs
                </span>
                <span>
                  {skill.completed_milestones} / {skill.total_milestones}{" "}
                  milestones
                </span>
                <span>
                  {skill.completed_resources} / {skill.total_resources}{" "}
                  resources
                </span>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
