package com.hanip.backend.global.api;

import com.hanip.backend.global.exception.ApiException;
import com.hanip.backend.global.exception.CommonErrorCode;
import com.hanip.backend.global.exception.ErrorCode;
import com.hanip.backend.global.exception.SystemErrorCode;
import com.hanip.backend.user.exception.UserErrorCode;
import java.util.Map;
import java.util.stream.Collectors;
import lombok.extern.slf4j.Slf4j;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/**
 * Naengu 버전을 단순화 — ApiException, MethodArgumentNotValidException,
 * DataIntegrityViolationException, Exception(fallback)만 유지.
 * (plan 10 global 도메인 스펙, plan 17로 uk_user_provider_id 추가)
 */
@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {

    private static final Map<String, ErrorCode> CONSTRAINT_ERROR_CODES = Map.of(
            "uk_user_provider_id", UserErrorCode.PROVIDER_ID_DUPLICATE
    );

    @ExceptionHandler(ApiException.class)
    public ResponseEntity<Api<Void>> handleApiException(ApiException e) {
        ErrorCode errorCode = e.getErrorCode();
        logClientError("ApiException", errorCode, e.getMessage());
        return ResponseEntity.status(errorCode.status()).body(Api.error(errorCode));
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Api<Void>> handleMethodArgumentNotValid(MethodArgumentNotValidException e) {
        String details = e.getBindingResult().getFieldErrors().stream()
                .map(this::formatFieldError)
                .collect(Collectors.joining(", "));

        logClientError("ValidationError", CommonErrorCode.INVALID_INPUT, details);
        return ResponseEntity
                .status(CommonErrorCode.INVALID_INPUT.status())
                .body(Api.error(CommonErrorCode.INVALID_INPUT));
    }

    private String formatFieldError(FieldError fe) {
        return fe.getField() + ": " + fe.getDefaultMessage();
    }

    @ExceptionHandler(DataIntegrityViolationException.class)
    public ResponseEntity<Api<Void>> handleDataIntegrityViolation(DataIntegrityViolationException e) {
        String constraintName = extractConstraintName(e);
        ErrorCode errorCode = constraintName != null
                ? CONSTRAINT_ERROR_CODES.getOrDefault(constraintName, SystemErrorCode.DATABASE_INCONSISTENCY)
                : SystemErrorCode.DATABASE_INCONSISTENCY;

        if (constraintName != null && CONSTRAINT_ERROR_CODES.containsKey(constraintName)) {
            logClientError("DataIntegrityViolation", errorCode, "constraint=" + constraintName);
        } else {
            log.error("DataIntegrityViolation(unknown). constraint={}, mappedCode={}",
                    constraintName, errorCode.code(), e);
        }

        return ResponseEntity.status(errorCode.status()).body(Api.error(errorCode));
    }

    private String extractConstraintName(Throwable e) {
        Throwable current = e;
        while (current != null) {
            if (current instanceof org.hibernate.exception.ConstraintViolationException violation) {
                return violation.getConstraintName();
            }
            current = current.getCause();
        }
        return null;
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<Api<Void>> handleUnexpected(Exception e) {
        ErrorCode errorCode = SystemErrorCode.INTERNAL_ERROR;
        log.error("Unexpected: code={}", errorCode.code(), e);
        return ResponseEntity.status(errorCode.status()).body(Api.error(errorCode));
    }

    private void logClientError(String type, ErrorCode code, String details) {
        if (details == null || details.isBlank()) {
            log.warn("{}: code={}", type, code.code());
            return;
        }
        log.warn("{}: code={}, details={}", type, code.code(), details);
    }
}
