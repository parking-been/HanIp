package com.hanip.backend.user.service;

import com.hanip.backend.global.exception.ApiException;
import com.hanip.backend.user.domain.model.User;
import com.hanip.backend.user.exception.UserErrorCode;
import com.hanip.backend.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class UserService {

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;

    @Transactional
    public Long signup(String email, String rawPassword, String name, Integer age,
                        String incomeType, Long salary, String housingType,
                        Boolean ownsHouse, Long monthlyRent) {
        ensureEmailNotDuplicated(email);

        String passwordHash = passwordEncoder.encode(rawPassword);
        User user = User.create(email, passwordHash, name, age, incomeType, salary,
                housingType, ownsHouse, monthlyRent);
        return userRepository.save(user).getId();
    }

    private void ensureEmailNotDuplicated(String email) {
        if (userRepository.existsByEmail(email)) {
            throw new ApiException(UserErrorCode.EMAIL_DUPLICATE);
        }
    }
}
