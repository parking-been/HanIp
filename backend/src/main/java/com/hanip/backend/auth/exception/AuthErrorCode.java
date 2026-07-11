package com.hanip.backend.auth.exception;

import com.hanip.backend.global.exception.ErrorCode;
import org.springframework.http.HttpStatus;

public enum AuthErrorCode implements ErrorCode {
    INVALID_CREDENTIALS("INVALID_CREDENTIALS", "인증 정보가 유효하지 않습니다.", HttpStatus.UNAUTHORIZED),
    INVALID_GOOGLE_TOKEN("INVALID_GOOGLE_TOKEN", "유효하지 않은 Google 인증입니다.", HttpStatus.UNAUTHORIZED);

    private final String code;
    private final String message;
    private final HttpStatus status;

    AuthErrorCode(String code, String message, HttpStatus status) {
        this.code = code;
        this.message = message;
        this.status = status;
    }

    @Override
    public String code() {
        return code;
    }

    @Override
    public String message() {
        return message;
    }

    @Override
    public HttpStatus status() {
        return status;
    }
}
