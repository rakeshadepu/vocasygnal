
export type LearningStatus = 'planned' | 'in_progress' | 'completed'

export type LearningActivityType =
  | 'learning_goal'
  | 'learning_resource'
  | 'learning_milestone'

export interface LearningOverview {
  total_goals: number
  completed_goals: number
  in_progress_goals: number
  planned_goals: number
  completion_percentage: number
}

export interface LearningHours {
  total_estimated_hours: number
  completed_hours: number
  remaining_hours: number
}

export interface LearningResourceAnalytics {
  total_resources: number
  completed_resources: number
  in_progress_resources: number
  planned_resources: number
  completion_percentage: number
}

export interface LearningMilestoneAnalytics {
  total_milestones: number
  completed_milestones: number
  in_progress_milestones: number
  planned_milestones: number
  completion_percentage: number
}

export interface LearningMilestoneHours {
  total_estimated_hours: number
  completed_hours: number
  remaining_hours: number
  completion_percentage: number
}

export interface SkillLearningProgress {
  skill_id: string
  skill_name: string
  goal_status: LearningStatus
  estimated_hours: number
  completed_hours: number
  remaining_hours: number
  total_resources: number
  completed_resources: number
  completion_percentage: number
  total_milestones: number
  completed_milestones: number
  in_progress_milestones: number
  planned_milestones: number
  milestone_completion_percentage: number
}

export interface RecentLearningActivity {
  activity_type: LearningActivityType
  item_name: string
  status: LearningStatus
  updated_at: string
}

export interface LearningProgressResponse {
  candidate_id: string
  overview: LearningOverview
  hours: LearningHours
  resources: LearningResourceAnalytics
  milestones: LearningMilestoneAnalytics
  milestone_hours: LearningMilestoneHours
  skill_progress: SkillLearningProgress[]
  recent_activity: RecentLearningActivity[]
}
