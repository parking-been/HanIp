package com.hanip.backend.chat.repository;

import com.hanip.backend.chat.domain.model.ChatSession;
import com.hanip.backend.user.domain.model.User;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ChatSessionRepository extends JpaRepository<ChatSession, Long> {

    Optional<ChatSession> findByUserAndStatus(User user, ChatSession.Status status);
}
