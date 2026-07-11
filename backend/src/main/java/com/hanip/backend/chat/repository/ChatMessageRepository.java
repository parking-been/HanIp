package com.hanip.backend.chat.repository;

import com.hanip.backend.chat.domain.model.ChatMessage;
import com.hanip.backend.user.domain.model.User;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ChatMessageRepository extends JpaRepository<ChatMessage, Long> {

    List<ChatMessage> findByUserOrderByCreatedAtAsc(User user);
}
