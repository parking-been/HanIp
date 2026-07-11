package com.hanip.backend.chat.service;

import com.hanip.backend.chat.dto.FastApiChatRequest;
import com.hanip.backend.chat.dto.FastApiChatResponse;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import tools.jackson.databind.JsonNode;

/** Spring의 RestClient로 FastAPI(ai/)를 호출 (plan 10/11 FastApiClient 스펙). */
@Component
public class FastApiClient {

    private final RestClient restClient;

    public FastApiClient(@Value("${fastapi.base-url}") String baseUrl) {
        this.restClient = RestClient.builder()
                .baseUrl(baseUrl)
                // 기본 JDK HttpClient 기반 팩토리가 uvicorn(h11)과 body 전송에서 문제를 일으킴
                // (헤더/Content-Length는 정상인데 FastAPI엔 body가 빈 채로 도착) - 더 단순한
                // HttpURLConnection 기반으로 강제해서 해결.
                .requestFactory(new SimpleClientHttpRequestFactory())
                .build();
    }

    public FastApiChatResponse chatMessage(FastApiChatRequest request) {
        return restClient.post()
                .uri("/chat/message")
                .contentType(MediaType.APPLICATION_JSON)
                .body(request)
                .retrieve()
                .body(FastApiChatResponse.class);
    }

    public JsonNode benefitsScan(Map<String, Object> profile) {
        return restClient.post()
                .uri("/benefits/scan")
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of("profile", profile))
                .retrieve()
                .body(JsonNode.class);
    }
}
