package com.hanip.backend.auth.controller;

import com.hanip.backend.auth.dto.GoogleLoginRequest;
import com.hanip.backend.auth.dto.LoginResponse;
import com.hanip.backend.auth.service.AuthService;
import com.hanip.backend.global.api.Api;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;

    @PostMapping("/google")
    public ResponseEntity<Api<LoginResponse>> loginWithGoogle(@Valid @RequestBody GoogleLoginRequest request) {
        LoginResponse response = authService.loginWithGoogle(request.getIdToken());
        return ResponseEntity.ok(Api.success(response));
    }
}
