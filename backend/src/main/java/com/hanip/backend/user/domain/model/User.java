package com.hanip.backend.user.domain.model;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.persistence.UniqueConstraint;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.SoftDelete;

/**
 * "user"는 H2/PostgreSQL 둘 다 예약어라 테이블명은 "users"로 둔다.
 * 연말정산 프로필 필드(age~monthlyRent)는 ai/data/user_profile.json,
 * frontend/src/stores/profile.js와 필드 의미를 맞춘 것 (plan 10 user 도메인 스펙).
 */
@Getter
@Entity
@Table(name = "users", uniqueConstraints = @UniqueConstraint(name = "uk_user_email", columnNames = "email"))
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@SoftDelete
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String email;

    @Column(nullable = false)
    private String passwordHash;

    @Column(nullable = false)
    private String name;

    private Integer age;

    private String incomeType;

    private Long salary;

    private String housingType;

    private Boolean ownsHouse;

    private Long monthlyRent;

    private User(String email, String passwordHash, String name, Integer age, String incomeType,
                  Long salary, String housingType, Boolean ownsHouse, Long monthlyRent) {
        this.email = email;
        this.passwordHash = passwordHash;
        this.name = name;
        this.age = age;
        this.incomeType = incomeType;
        this.salary = salary;
        this.housingType = housingType;
        this.ownsHouse = ownsHouse;
        this.monthlyRent = monthlyRent;
    }

    public static User create(String email, String passwordHash, String name, Integer age,
                               String incomeType, Long salary, String housingType,
                               Boolean ownsHouse, Long monthlyRent) {
        return new User(email, passwordHash, name, age, incomeType, salary, housingType, ownsHouse, monthlyRent);
    }
}
