package com.hanip.backend.user.controller;

import com.hanip.backend.global.api.Api;
import com.hanip.backend.user.dto.SignupRequest;
import com.hanip.backend.user.dto.SignupResponse;
import com.hanip.backend.user.service.UserService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/users")
@RequiredArgsConstructor
public class UserController {

    private final UserService userService;

    @PostMapping("/signup")
    public ResponseEntity<Api<SignupResponse>> signup(@Valid @RequestBody SignupRequest request) {
        Long id = userService.signup(
                request.getEmail(), request.getPassword(), request.getName(), request.getAge(),
                request.getIncomeType(), request.getSalary(), request.getHousingType(),
                request.getOwnsHouse(), request.getMonthlyRent());
        return ResponseEntity.status(HttpStatus.CREATED).body(Api.success(new SignupResponse(id)));
    }
}
