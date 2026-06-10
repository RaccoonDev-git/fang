# 移动端打包指南

## 前置要求

1. **Node.js** 16+ 已安装
2. **Android Studio** 已安装（用于打包 APK）
3. **JDK 17+** 已安装

## 快速开始

### 1. 安装依赖

```bash
cd anti_fraud_system/web-frontend
npm install
```

### 2. 构建 Web 版本

```bash
npm run build
```

### 3. 初始化 Capacitor（首次）

```bash
npx cap init anti-fraud-app com.antifraud.app --web-dir dist
```

### 4. 添加 Android 平台（首次）

```bash
npx cap add android
```

### 5. 同步代码到 Android 项目

```bash
npx cap sync
```

### 6. 打开 Android Studio

```bash
npx cap open android
```

### 7. 打包 APK

在 Android Studio 中：
1. 菜单 → Build → Build Bundle(s) / APK(s) → Build APK(s)
2. 等待构建完成
3. APK 文件位于：`android/app/build/outputs/apk/debug/app-debug.apk`

## 一键打包命令

```bash
npm run mobile:build
```

这会自动执行：构建 → 同步 → 打开 Android Studio

## 配置 API 地址

### 开发环境

编辑 `capacitor.config.ts`：

```typescript
server: {
  url: 'http://你的电脑IP:8080',
  cleartext: true,
}
```

### 生产环境

需要配置 HTTPS 或修改 `network_security_config.xml` 允许 HTTP。

## 常见问题

### Q: 打包后 App 无法连接后端？

A: 需要确保：
1. 手机和电脑在同一局域网
2. 后端服务器运行中
3. 配置正确的 IP 地址

### Q: 如何打包发布版 APK？

A: 在 Android Studio 中：
1. 菜单 → Build → Generate Signed Bundle / APK
2. 创建或选择 keystore
3. 选择 release 构建类型

### Q: 如何更新 App 内容？

A: 修改代码后重新执行：
```bash
npm run build
npx cap sync
```

然后在 Android Studio 中重新构建。
