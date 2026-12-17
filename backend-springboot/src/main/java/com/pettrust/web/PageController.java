package com.pettrust.web;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.Paths;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.core.io.FileSystemResource;
import org.springframework.core.io.Resource;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** 首页托管：/ 与 /index.html 都返回项目根目录的 index.html。 */
@RestController
public class PageController {

    private final Path root;

    public PageController(@Value("${app.root-dir:..}") String rootDir) {
        this.root = Paths.get(rootDir).toAbsolutePath().normalize();
    }

    @GetMapping({"/", "/index.html"})
    public ResponseEntity<Resource> index() {
        FileSystemResource res = new FileSystemResource(root.resolve("index.html"));
        if (!res.exists()) {
            String tip = "找不到 index.html，请确认 app.root-dir 指向项目根目录（当前：" + root + "）";
            return ResponseEntity.status(500)
                    .contentType(new MediaType(MediaType.TEXT_PLAIN, StandardCharsets.UTF_8))
                    .body(new ByteArrayResource(tip.getBytes(StandardCharsets.UTF_8)));
        }
        return ResponseEntity.ok()
                .contentType(new MediaType(MediaType.TEXT_HTML, StandardCharsets.UTF_8))
                .body(res);
    }
}
