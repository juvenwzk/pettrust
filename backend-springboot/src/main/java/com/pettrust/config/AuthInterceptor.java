package com.pettrust.config;

import com.pettrust.common.ApiException;
import com.pettrust.model.User;
import com.pettrust.service.AuthService;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.cors.CorsUtils;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

/**
 * 鉴权拦截器：
 * 1. 任何带 Bearer token 的请求都会尝试解析出登录用户，放到 request attribute 里；
 * 2. 标了 @RequireLogin 的接口未登录返回 401；
 * 3. 标了 @RequireAdmin 的接口还要求 role = ADMIN，否则 403。
 */
@Component
public class AuthInterceptor implements HandlerInterceptor {

    public static final String USER_ATTR = "PT_USER";

    private final AuthService authService;

    public AuthInterceptor(AuthService authService) {
        this.authService = authService;
    }

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) {
        if (CorsUtils.isPreFlightRequest(request)) {
            return true;
        }
        User user = authService.sessionUser(tokenOf(request)).orElse(null);
        if (user != null) {
            request.setAttribute(USER_ATTR, user);
        }
        if (!(handler instanceof HandlerMethod)) {
            return true;
        }
        HandlerMethod hm = (HandlerMethod) handler;
        boolean needAdmin = hm.hasMethodAnnotation(RequireAdmin.class)
                || hm.getBeanType().isAnnotationPresent(RequireAdmin.class);
        boolean needLogin = needAdmin
                || hm.hasMethodAnnotation(RequireLogin.class)
                || hm.getBeanType().isAnnotationPresent(RequireLogin.class);
        if (needLogin && user == null) {
            throw new ApiException(HttpStatus.UNAUTHORIZED, "登录状态已失效，请重新登录");
        }
        if (needAdmin && !"ADMIN".equals(user.role())) {
            throw new ApiException(HttpStatus.FORBIDDEN, "仅调度管理员可以执行该操作");
        }
        return true;
    }

    public static String tokenOf(HttpServletRequest request) {
        return tokenOf(request.getHeader("Authorization"));
    }

    public static String tokenOf(String authorization) {
        if (authorization != null && authorization.regionMatches(true, 0, "Bearer ", 0, 7)) {
            return authorization.substring(7).trim();
        }
        return "";
    }
}