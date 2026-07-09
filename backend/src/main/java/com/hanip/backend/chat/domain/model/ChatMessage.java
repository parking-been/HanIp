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

/**
 * user(FK)로 직접 연결 — session(FK)가 아니라 user(FK)인 이유는, GET /api/chat/history가
 * 여러 ChatSession(혜택별 대화 에피소드)에 걸친 유저의 전체 대화 타임라인을 보여줘야
 * 해서다. session에 종속시키면 히스토리 조회 때마다 join이 필요해진다.
 */
@Getter
@Entity
@Table(name = "chat_messages")
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class ChatMessage {

    public enum Role { USER, ASSISTANT }

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    // User가 @SoftDelete라 LAZY 프록시 생성이 Hibernate에서 지원 안 됨(UnsupportedMappingException)
    // -> EAGER로 둔다 (JPA @ManyToOne 기본값이기도 함).
    @ManyToOne(fetch = FetchType.EAGER)
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    @Enumerated(EnumType.STRING)
    private Role role;

    @Lob
    private String content;

    @CreationTimestamp
    private LocalDateTime createdAt;

    private ChatMessage(User user, Role role, String content) {
        this.user = user;
        this.role = role;
        this.content = content;
    }

    public static ChatMessage create(User user, Role role, String content) {
        return new ChatMessage(user, role, content);
    }
}
