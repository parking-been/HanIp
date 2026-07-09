package com.hanip.backend.chat.dto;

import java.time.LocalDateTime;
import tools.jackson.databind.PropertyNamingStrategies;
import tools.jackson.databind.annotation.JsonNaming;

@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public record ChatHistoryItem(String role, String content, LocalDateTime createdAt) {
}
