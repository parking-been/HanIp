package com.hanip.backend.auth.service;

import com.hanip.backend.auth.exception.AuthErrorCode;
import com.hanip.backend.auth.token.JwtTokenProvider;
import com.hanip.backend.global.exception.ApiException;
import com.hanip.backend.user.domain.model.User;
import com.hanip.backend.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class AuthService {

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtTokenProvider jwtTokenProvider;

    @Transactional(readOnly = true)
    public String login(String email, String rawPassword) {
        User user = userRepository.findByEmail(email)
                .orElseThrow(() -> new ApiException(AuthErrorCode.INVALID_CREDENTIALS));

        if (!passwordEncoder.matches(rawPassword, user.getPasswordHash())) {
            throw new ApiException(AuthErrorCode.INVALID_CREDENTIALS);
        }

        return jwtTokenProvider.generate(user.getId());
    }
}
