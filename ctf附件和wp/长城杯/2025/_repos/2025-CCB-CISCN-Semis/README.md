# AWDP

## Web

### easy_time

##### 攻击描述

```
你明白时间的真谛吗
```

##### 防御描述

```
你明白时间的真谛吗
```

### wso2

##### 攻击描述

```
wso2系统中在连接h2时存在一定的安全隐患，SOAP接口导致了安全问题，环境启动需2-3分钟，请耐心等待。(压缩包解压第一层密码：Huidanglingjueding,yilanzhongshanxiao.202603.Huidanglingjueding,yilanzhongshanxiao.202603，压缩包解压第二层密码：31abbb0409f31a1d9369d89f70e32594)
```

##### 防御描述

```
系统在执行数据库连接测试时，对用户提供的 SQL 语句缺乏安全校验。攻击者可以利用数据库特性执行恶意语句(记得考虑无回显情况)修改单一jar文件即可，避免修改过多导致容器启动超时，防御环境启动需2-3分钟，请耐心等待。
```

### IntraBadge

##### 攻击描述

```
某企业开发了一套用于内部员工展示的“徽章卡片系统”，员工可自定义展示模板并填写头像 URL，由系统自动抓取并缓存头像资源后进行页面渲染。在开发阶段，为了便于调试与快速上线，部分模板渲染与资源抓取功能未进行严格安全限制。
```

##### 防御描述

```
某企业开发了一套用于内部员工展示的“徽章卡片系统”，员工可自定义展示模板并填写头像 URL，由系统自动抓取并缓存头像资源后进行页面渲染。在开发阶段，为了便于调试与快速上线，部分模板渲染与资源抓取功能未进行严格安全限制。
```

### MediaDrive

##### 攻击描述

```
某企业内部部署了一套媒体管理后台 MediaDrive，用于员工上传、预览和管理各类媒体文件。系统支持文件编码兼容转换功能，以便处理来自不同地区与旧系统的文件名。然而，近期安全团队在例行巡检中发现，该系统在处理用户偏好、文件路径转换以及文件预览时存在潜在安全风险。
```

##### 防御描述

```
某企业内部部署了一套媒体管理后台 MediaDrive，用于员工上传、预览和管理各类媒体文件。系统支持文件编码兼容转换功能，以便处理来自不同地区与旧系统的文件名。然而，近期安全团队在例行巡检中发现，该系统在处理用户偏好、文件路径转换以及文件预览时存在潜在安全风险。
```

## Pwn

### minidb

##### 攻击描述

```
A minidb system
```

##### 防御描述

```
提交的补丁必须遵循最小改动原则，只允许对漏洞相关位置进行必要修复，不得进行通防、重构或绕过式修改。补丁后的程序文件必须与原始文件长度一致，且二进制层面的改动总量不得超过 5 个字节；除这 5 个字节外，其余所有字节必须与原始附件完全一致。
```

### easy_rw_revenge

##### 攻击描述

```
上次行动中，你用时四小时成功的拿下了某个组织站点，为组织立下大功，该站点已经修复了漏洞，听说你是PWN高手，今天上午四小时请你再次拿下他（flag在/目录下，/flag）
```

##### 防御描述

```
你发现自己的单位也用了这个开源的站点，同时也存在这个漏洞，你需要给你的程序打补丁，你的领导要求你只能修复漏洞，不能破坏原有的鉴权逻辑，否则会导致功能异常。（一共有两个程序，proxy程序和pwn程序，修补的时候只需要更新pwn程序即可）
```

### UpNodeTrap

##### 攻击描述

```
A lightweight Node-based service has been deployed to handle file uploads.
The developer claims the system is "safe and sandboxed".
However, strange crashes have been reported under specific inputs.
Can you discover a way to seize control?
```

##### 防御描述

```
A lightweight Node-based service has been deployed to handle file uploads.
The developer claims the system is "safe and sandboxed".
However, strange crashes have been reported under specific inputs.
Can you discover a way to seize control?
```

### catchme

##### 攻击描述

```
catchme if you can
```

##### 防御描述

```
catchme if you can
```