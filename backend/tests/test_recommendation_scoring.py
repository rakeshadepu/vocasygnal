from app.services.recommendation_service import JobRecommendationService


def test_proficiency_scores():
    assert JobRecommendationService._proficiency_score("beginner") == 0.40
    assert JobRecommendationService._proficiency_score("intermediate") == 0.65
    assert JobRecommendationService._proficiency_score("advanced") == 0.85
    assert JobRecommendationService._proficiency_score("expert") == 1.00


def test_experience_scores():
    assert JobRecommendationService._experience_score(None) == 0.50
    assert JobRecommendationService._experience_score(0) == 0.0
    assert round(JobRecommendationService._experience_score(1), 2) == 0.33
    assert JobRecommendationService._experience_score(3) == 1.0
    assert JobRecommendationService._experience_score(5) == 1.0


def test_requirement_weights():
    assert JobRecommendationService._requirement_weight(None) == 1.0
    assert JobRecommendationService._requirement_weight(0.0) == 1.0
    assert JobRecommendationService._requirement_weight(0.5) == 1.5
    assert JobRecommendationService._requirement_weight(1.0) == 2.0


def test_requirement_weight_is_bounded():
    assert JobRecommendationService._requirement_weight(-0.5) == 1.0
    assert JobRecommendationService._requirement_weight(1.5) == 2.0
