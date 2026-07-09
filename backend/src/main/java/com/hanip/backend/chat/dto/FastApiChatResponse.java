package com.hanip.backend.chat.dto;

import tools.jackson.databind.JsonNode;
import tools.jackson.databind.PropertyNamingStrategies;
import tools.jackson.databind.annotation.JsonNaming;

/** ai/api/main.py의 ChatMessageResponse와 필드명이 1:1로 맞아야 한다 (plan 11 §6). */
@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public record FastApiChatResponse(
        String replyType,
        String message,
        JsonNode card,
        JsonNode pendingCondition,
        JsonNode pendingReport
) {
}
