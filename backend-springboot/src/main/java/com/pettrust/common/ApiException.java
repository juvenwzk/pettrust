package com.pettrust.common;

import org.springframework.http.HttpStatus;

/** 业务异常：携带 HTTP 状态码与可直接展示给用户的中文提示。 */
public class ApiException extends RuntimeException {

    private final HttpStatus status;

    public ApiException(HttpStatus status, String message) {
        super(message);
        this.status = status;
    }

    public ApiException(int code, String message) {
        this(HttpStatus.valueOf(code), message);
    }

    public HttpStatus getStatus() {
        return status;
    }
}