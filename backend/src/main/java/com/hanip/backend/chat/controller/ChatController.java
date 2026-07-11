package com.hanip.backend.chat.controller;

import com.hanip.backend.auth.annotation.AuthUser;
import com.hanip.backend.chat.dto.ChatHistoryItem;
import com.hanip.backend.chat.dto.ChatMessageRequest;
import com.hanip.backend.chat.dto.ChatMessageResponse;
import com.hanip.backend.chat.dto.ChatStartRequest;
import com.hanip.backend.chat.service.ChatOrchestrationService;
import com.hanip.backend.global.api.Api;
import com.hanip.backend.user.domain.model.User;
import jakarta.validation.Valid;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.JsonNode;

@RestController
@RequiredArgsConstructor
public class ChatController {

    private final ChatOrchestrationService chatOrchestrationService;

    @PostMapping("/api/chat/start")
    public ResponseEntity<Api<ChatMessageResponse>> start(
            @AuthUser User user, @Valid @RequestBody ChatStartRequest request) {
        ChatMessageResponse result = chatOrchestrationService.startChat(user, request.getTagName());
        return ResponseEntity.status(HttpStatus.CREATED).body(Api.success(result));
    }

    @PostMapping("/api/chat/message")
    public ResponseEntity<Api<ChatMessageResponse>> message(
            @AuthUser User user, @Valid @RequestBody ChatMessageRequest request) {
        ChatMessageResponse result = chatOrchestrationService.handleMessage(user, request.getText());
        return ResponseEntity.status(HttpStatus.CREATED).body(Api.success(result));
    }

    @GetMapping("/api/chat/history")
    public ResponseEntity<Api<List<ChatHistoryItem>>> history(@AuthUser User user) {
        List<ChatHistoryItem> items = chatOrchestrationService.getHistory(user).stream()
                .map(m -> new ChatHistoryItem(m.getRole().name(), m.getContent(), m.getCreatedAt()))
                .toList();
        return ResponseEntity.ok(Api.success(items));
    }

    @GetMapping("/api/benefits")
    public ResponseEntity<Api<JsonNode>> benefits(@AuthUser User user) {
        JsonNode result = chatOrchestrationService.scanBenefits(user);
        return ResponseEntity.ok(Api.success(result));
    }
}
