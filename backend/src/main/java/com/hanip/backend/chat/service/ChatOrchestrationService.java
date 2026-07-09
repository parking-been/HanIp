package com.hanip.backend.chat.service;

import com.hanip.backend.chat.domain.model.ChatMessage;
import com.hanip.backend.chat.domain.model.ChatSession;
import com.hanip.backend.chat.dto.ChatMessageResponse;
import com.hanip.backend.chat.dto.FastApiChatRequest;
import com.hanip.backend.chat.dto.FastApiChatResponse;
import com.hanip.backend.chat.repository.ChatMessageRepository;
import com.hanip.backend.chat.repository.ChatSessionRepository;
import com.hanip.backend.user.domain.model.User;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

/**
 * plan 11 §"backend 쪽 설계" 그대로 — Spring은 대화 루프를 스스로 돌지 않는다. 매번
 * ai/의 /chat/message를 1회 호출하고, 그 결과(pending_condition/pending_report)를
 * ChatSession에 그대로 저장했다가 다음 턴에 다시 실어 보내는 "전달 + 영속화" 역할만 한다.
 */
@Service
@RequiredArgsConstructor
public class ChatOrchestrationService {

    private final ChatSessionRepository chatSessionRepository;
    private final ChatMessageRepository chatMessageRepository;
    private final FastApiClient fastApiClient;
    private final ObjectMapper objectMapper;

    /** 경로 B: 후보 카드 클릭(혜택 시작). 아직 ChatSession이 없는 첫 호출. */
    @Transactional
    public ChatMessageResponse startChat(User user, String tagName) {
        FastApiChatResponse response = fastApiClient.chatMessage(
                new FastApiChatRequest(null, tagName, buildProfile(user), null, null));
        return applyResponse(user, null, response);
    }

    /** 경로 A(조건 답변)/D(자유 텍스트) 공용 — ACTIVE 세션 유무로 FastAPI가 알아서 갈린다. */
    @Transactional
    public ChatMessageResponse handleMessage(User user, String text) {
        ChatSession session = chatSessionRepository
                .findByUserAndStatus(user, ChatSession.Status.ACTIVE)
                .orElse(null);

        JsonNode pendingCondition = session != null ? readJson(session.getPendingConditionJson()) : null;
        JsonNode pendingReport = session != null ? readJson(session.getPendingReportJson()) : null;

        chatMessageRepository.save(ChatMessage.create(user, ChatMessage.Role.USER, text));

        FastApiChatResponse response = fastApiClient.chatMessage(
                new FastApiChatRequest(text, null, buildProfile(user), pendingCondition, pendingReport));

        return applyResponse(user, session, response);
    }

    @Transactional(readOnly = true)
    public List<ChatMessage> getHistory(User user) {
        return chatMessageRepository.findByUserOrderByCreatedAtAsc(user);
    }

    @Transactional(readOnly = true)
    public JsonNode scanBenefits(User user) {
        return fastApiClient.benefitsScan(buildProfile(user));
    }

    private ChatMessageResponse applyResponse(User user, ChatSession session, FastApiChatResponse response) {
        boolean finished = "card".equals(response.replyType()) || "text".equals(response.replyType());

        if (finished) {
            if (session != null) {
                session.complete();
            }
        } else {
            if (session == null) {
                session = ChatSession.start(user);
                chatSessionRepository.save(session);
            }
            session.advance(writeJson(response.pendingCondition()), writeJson(response.pendingReport()));
        }

        // JsonNode 필드는 JSON null이 와도 자바 null이 아니라 NullNode로 역직렬화되므로
        // "!= null"로는 못 걸러낸다 - reply_type으로 직접 판단해야 함.
        String assistantContent = "card".equals(response.replyType())
                ? writeJson(response.card())
                : response.message();
        chatMessageRepository.save(ChatMessage.create(user, ChatMessage.Role.ASSISTANT, assistantContent));

        return new ChatMessageResponse(response.replyType(), response.message(), response.card());
    }

    private Map<String, Object> buildProfile(User user) {
        Map<String, Object> profile = new HashMap<>();
        profile.put("name", user.getName());
        profile.put("age", user.getAge());
        profile.put("income_type", user.getIncomeType());
        profile.put("salary", user.getSalary());
        profile.put("housing_type", user.getHousingType());
        profile.put("owns_house", user.getOwnsHouse());
        profile.put("monthly_rent", user.getMonthlyRent());
        return profile;
    }

    private JsonNode readJson(String json) {
        return json == null ? null : objectMapper.readTree(json);
    }

    private String writeJson(JsonNode node) {
        // JSON null은 자바 null이 아니라 NullNode로 오므로 isNull()도 같이 확인해야 한다.
        return (node == null || node.isNull()) ? null : objectMapper.writeValueAsString(node);
    }
}
