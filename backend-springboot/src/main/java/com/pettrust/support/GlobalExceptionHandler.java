package com.pettrust.support;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.logging.Level;
import java.util.logging.Logger;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.servlet.NoHandlerFoundException;

/** 统一错误响应：前端按 { detail: "中文提示" } 解析，和原 FastAPI 版保持一致。 */
@RestControllerAdvice
public class GlobalExceptionHandler {

    private static final Logger LOG = Logger.getLogger(GlobalExceptionHandler.class.getName());

    @ExceptionHandler(ApiException.class)
    public ResponseEntity<Map<String, Object>> handleApi(ApiException e) {
        return body(e.getStatus(), e.getMessage());
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    public ResponseEntity<Map<String, Object>> handleBadJson(HttpMessageNotReadableException e) {
        return body(422, "请求体不是合法 JSON，请检查表单填写");
    }

    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    public ResponseEntity<Map<String, Object>> handleMethod(HttpRequestMethodNotSupportedException e) {
        return body(405, "该接口不支持 " + e.getMethod() + " 请求");
    }

    @ExceptionHandler(NoHandlerFoundException.class)
    public ResponseEntity<Map<String, Object>> handleNoHandler(NoHandlerFoundException e) {
        return body(404, "接口不存在：" + e.getRequestURL());
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<Map<String, Object>> handleOther(Exception e) {
        LOG.log(Level.SEVERE, "未处理异常", e);
        String msg = e.getMessage();
        if (msg != null && (msg.contains("Access denied") || msg.contains("Communications link failure"))) {
            msg = "连不上 MySQL，请确认服务已启动、账号密码正确（backend-springboot/src/main/resources/application.yml）";
        } else {
            msg = "服务器开小差了：" + (msg == null ? e.getClass().getSimpleName() : msg);
        }
        return body(500, msg);
    }

    private ResponseEntity<Map<String, Object>> body(int status, String detail) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("detail", detail);
        return ResponseEntity.status(HttpStatus.valueOf(status)).body(m);
    }
}
