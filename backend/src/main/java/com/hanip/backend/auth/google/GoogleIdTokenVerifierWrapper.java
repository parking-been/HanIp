package com.hanip.backend.auth.google;

import com.google.api.client.googleapis.auth.oauth2.GoogleIdToken;
import com.google.api.client.googleapis.auth.oauth2.GoogleIdTokenVerifier;
import com.google.api.client.http.javanet.NetHttpTransport;
import com.google.api.client.json.gson.GsonFactory;
import com.hanip.backend.auth.exception.AuthErrorCode;
import com.hanip.backend.global.exception.ApiException;
import java.io.IOException;
import java.security.GeneralSecurityException;
import java.util.Collections;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Google 공식 라이브러리(google-api-client)의 {@link GoogleIdTokenVerifier}를 감싸는 래퍼
 * (plan 17 §3-1, §6 질문 3). 서명/발급자(iss)/대상(aud == google.client-id)/만료(exp)를 모두
 * 검증한 뒤 클레임(Payload)만 돌려준다 — 검증 실패/null 시 INVALID_GOOGLE_TOKEN.
 */
@Component
public class GoogleIdTokenVerifierWrapper {

    private final GoogleIdTokenVerifier verifier;

    public GoogleIdTokenVerifierWrapper(@Value("${google.client-id}") String clientId) {
        this.verifier = new GoogleIdTokenVerifier.Builder(new NetHttpTransport(), GsonFactory.getDefaultInstance())
                .setAudience(Collections.singletonList(clientId))
                .build();
    }

    public GoogleIdToken.Payload verify(String idToken) {
        try {
            GoogleIdToken googleIdToken = verifier.verify(idToken);
            if (googleIdToken == null) {
                throw new ApiException(AuthErrorCode.INVALID_GOOGLE_TOKEN);
            }
            return googleIdToken.getPayload();
        } catch (GeneralSecurityException | IOException | IllegalArgumentException e) {
            throw new ApiException(AuthErrorCode.INVALID_GOOGLE_TOKEN);
        }
    }
}
