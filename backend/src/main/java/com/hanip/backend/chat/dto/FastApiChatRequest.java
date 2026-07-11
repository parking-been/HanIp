package com.hanip.backend.chat.dto;

import java.util.Map;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.PropertyNamingStrategies;
import tools.jackson.databind.annotation.JsonNaming;

/**
 * ai/api/main.py의 ChatMessageRequest와 필드명이 1:1로 맞아야 한다 (plan 11 §6).
 * pendingCondition/pendingReport는 ChatSession에 저장된 불투명 JSON을 그대로 왕복시킨다.
 */
@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public record FastApiChatRequest(
        String text,
        String tagName,
        Map<String, Object> profile,
        JsonNode pendingCondition,
        JsonNode pendingReport
) {
}
