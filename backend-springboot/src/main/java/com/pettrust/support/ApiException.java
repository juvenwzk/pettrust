package com.pettrust.support;

/** 业务异常：带 HTTP 状态码与中文提示，由 GlobalExceptionHandler 转成 {"detail": "..."}。 */
public class ApiException extends RuntimeException {

    private final int status;

    public ApiException(int status, String message) {
        super(message);
        this.status = status;
    }

    public int getStatus() {
        return status;
    }

    public static ApiException badRequest(String msg) {
        return new ApiException(400, msg);
    }

    public static ApiException unauthorized(String msg) {
        return new ApiException(401, msg);
    }

    public static ApiException forbidden(String msg) {
        return new ApiException(403, msg);
    }

    public static ApiException notFound(String msg) {
        return new ApiException(404, msg);
    }

    public static ApiException conflict(String msg) {
        return new ApiException(409, msg);
    }

    public static ApiException invalid(String msg) {
        return new ApiException(422, msg);
    }
}
