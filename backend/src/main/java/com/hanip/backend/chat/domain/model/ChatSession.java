package com.hanip.backend.chat.domain.model;

import com.hanip.backend.user.domain.model.User;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.Lob;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.time.LocalDateTime;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;

/**
 * plan 11 §7 세션 정리 규칙을 이 엔티티가 캡슐화한다 — pending_* 필드는 FastAPI
 * /chat/message 응답을 그대로 실어 나르는 불투명한 JSON 텍스트라 Spring은 내용을
 * 모른 채로 저장/전달만 한다 ("전달 + 영속화"만 담당하는 얇은 계층, plan 11 설계).
 */
@Getter
@Entity
@Table(name = "chat_sessions")
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class ChatSession {

    public enum Status { ACTIVE, COMPLETE }

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    // User가 @SoftDelete라 LAZY 프록시 생성이 Hibernate에서 지원 안 됨(UnsupportedMappingException)
    // -> EAGER로 둔다 (JPA @ManyToOne 기본값이기도 함).
    @ManyToOne(fetch = FetchType.EAGER)
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    @Lob
    private String pendingConditionJson;

    @Lob
    private String pendingReportJson;

    @Enumerated(EnumType.STRING)
    private Status status;

    @CreationTimestamp
    private LocalDateTime createdAt;

    @UpdateTimestamp
    private LocalDateTime updatedAt;

    private ChatSession(User user) {
        this.user = user;
        this.status = Status.ACTIVE;
    }

    public static ChatSession start(User user) {
        return new ChatSession(user);
    }

    /** 미확인 조건 확인이 이어지는 중 — pending 상태 갱신, ACTIVE 유지. */
    public void advance(String pendingConditionJson, String pendingReportJson) {
        this.pendingConditionJson = pendingConditionJson;
        this.pendingReportJson = pendingReportJson;
    }

    /** 최종 카드 도달 — pending 필드 비우고 COMPLETE로 전환 (plan 11 §7). */
    public void complete() {
        this.status = Status.COMPLETE;
        this.pendingConditionJson = null;
        this.pendingReportJson = null;
    }
}
