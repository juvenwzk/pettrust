package com.pettrust.config;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.CacheControl;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

/**
 * Web 层配置：
 * 1) 放开 CORS（前端直接用 file:// 打开时也能调接口）
 * 2) 托管项目根目录的 static/ 与 assets/（原来是 FastAPI 的 StaticFiles）
 * 3) 前端外壳不走强缓存，改完 JS/CSS 普通刷新即生效
 */
@Configuration
public class WebConfig implements WebMvcConfigurer {

    private final Path root;

    public WebConfig(@Value("${app.root-dir:..}") String rootDir) {
        this.root = Paths.get(rootDir).toAbsolutePath().normalize();
    }

    private String dirUri(String name) {
        String uri = root.resolve(name).toUri().toString();
        return uri.endsWith("/") ? uri : uri + "/";
    }

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/**")
                .allowedOriginPatterns("*")
                .allowedMethods("GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS")
                .allowedHeaders("*")
                .maxAge(3600);
    }

    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        String staticDir = dirUri("static");
        registry.addResourceHandler("/static/**")
                .addResourceLocations(staticDir)
                .setCacheControl(CacheControl.noCache());
        if (Files.isDirectory(root.resolve("assets"))) {
            registry.addResourceHandler("/assets/**")
                    .addResourceLocations(dirUri("assets"))
                    .setCacheControl(CacheControl.noCache());
        }
    }

    @Bean
    public FilterRegistrationBean<OncePerRequestFilter> noStoreFilter() {
        OncePerRequestFilter filter = new OncePerRequestFilter() {
            @Override
            protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
                                            FilterChain chain) throws ServletException, IOException {
                String path = request.getRequestURI();
                if (path.equals("/") || path.startsWith("/index.html") || path.startsWith("/static/")) {
                    response.setHeader("Cache-Control", "no-cache, must-revalidate");
                    response.setHeader("Pragma", "no-cache");
                }
                chain.doFilter(request, response);
            }
        };
        FilterRegistrationBean<OncePerRequestFilter> bean = new FilterRegistrationBean<>(filter);
        bean.addUrlPatterns("/*");
        return bean;
    }
}
