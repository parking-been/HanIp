package com.hanip.backend.chat.dto;

import tools.jackson.databind.JsonNode;
import tools.jackson.databind.PropertyNamingStrategies;
import tools.jackson.databind.annotation.JsonNaming;

/**
 * card는 ai/의 RecommendationCard(reason/met_summary/unresolved_summary/next_action/
 * legal_basis)를 그대로 실어 나른다 — Spring이 필드를 몰라도 되게 JsonNode로 통과시킨다
 * (plan 11: Spring은 "전달 + 영속화"만 담당).
 */
@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public record ChatMessageResponse(String replyType, String message, JsonNode card) {
}
