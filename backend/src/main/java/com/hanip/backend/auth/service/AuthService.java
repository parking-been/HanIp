package com.hanip.backend.auth.service;

import com.google.api.client.googleapis.auth.oauth2.GoogleIdToken;
import com.hanip.backend.auth.dto.LoginResponse;
import com.hanip.backend.auth.google.GoogleIdTokenVerifierWrapper;
import com.hanip.backend.auth.token.JwtTokenProvider;
import com.hanip.backend.user.domain.model.User;
import com.hanip.backend.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class AuthService {

    private final UserRepository userRepository;
    private final JwtTokenProvider jwtTokenProvider;
    private final GoogleIdTokenVerifierWrapper googleIdTokenVerifierWrapper;

    /**
     * Google ID Token 검증 → providerId(sub) 기준 find-or-create → 기존 JWT 발급
     * (plan 17 §3-1). 로컬 이메일/비밀번호 로그인은 완전히 폐기됨.
     */
    @Transactional
    public LoginResponse loginWithGoogle(String idToken) {
        GoogleIdToken.Payload payload = googleIdTokenVerifierWrapper.verify(idToken);
        String providerId = payload.getSubject();
        String email = payload.getEmail();
        String name = (String) payload.get("name");

        User user = userRepository.findByProviderId(providerId).orElse(null);
        boolean isNewUser = user == null;
        if (isNewUser) {
            user = userRepository.save(User.createFromGoogle(providerId, email, name));
        }

        String token = jwtTokenProvider.generate(user.getId());
        return new LoginResponse(token, isNewUser);
    }
}
