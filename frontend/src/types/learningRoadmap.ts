import type { LearningStatus } from "./learningProgress";

export type {
  LearningStatus,
};

export type ResourceType =
  | "course"
  | "tutorial"
  | "documentation"
  | "project";

export type ResourceDifficulty =
  | "beginner"
  | "intermediate"
  | "advanced";

export type ResourceCostType = "free" | "paid";

export interface LearningGoal {
  id: string;
  skill_id: string;
  skill_name: string;
  stage: string;
  estimated_hours: number;
  jobs_requiring_skill: number;
  demand_percentage: number;
  priority: string;
  status: LearningStatus;
  created_at: string;
  updated_at: string;
  total_milestones: number;
  completed_milestones: number;
  milestone_completion_percentage: number;
  prerequisites: string[];
  missing_prerequisites: string[];
  is_ready: boolean;
  is_blocked: boolean;
}

export interface LearningRoadmapResponse {
  candidate_id: string;
  total_goals: number;
  completed_goals: number;
  in_progress_goals: number;
  planned_goals: number;
  total_estimated_hours: number;
  completed_estimated_hours: number;
  remaining_estimated_hours: number;
  completion_percentage: number;
  ready_goals: number;
  blocked_goals: number;
  goals: LearningGoal[];
}

export interface LearningMilestone {
  id: string;
  goal_id: string;
  title: string;
  description: string | null;
  estimated_hours: number;
  status: LearningStatus;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface LearningMilestoneCreate {
  title: string;
  description?: string;
  estimated_hours: number;
}

export interface LearningResource {
  id: string;
  title: string;
  description: string | null;
  url: string;
  provider: string;
  resource_type: ResourceType;
  difficulty: ResourceDifficulty;
  cost_type: ResourceCostType;
  estimated_hours: number | null;
  skill_ids: string[];
  skill_names: string[];
}

export interface LearningResourceCreate {
  title: string;
  description?: string;
  url: string;
  provider: string;
  resource_type: ResourceType;
  difficulty: ResourceDifficulty;
  cost_type: ResourceCostType;
  estimated_hours?: number;
  skill_ids: string[];
}

export interface LearningResourceRecommendation {
  resource: LearningResource;
  progress_id: string | null;
  status: LearningStatus | null;
  relevance_reason: string;
}

export interface LearningResourceRecommendationResponse {
  candidate_id: string;
  goal_id: string;
  skill_name: string;
  total_resources: number;
  resources: LearningResourceRecommendation[];
}

export interface LearningResourceProgressResponse {
  id: string;
  goal_id: string;
  resource_id: string;
  status: LearningStatus;
}

export interface LearningResourceFilters {
  resource_type?: ResourceType;
  difficulty?: ResourceDifficulty;
  cost_type?: ResourceCostType;
}
