# API文档

## 接口概览

Base URL: `/api/v1`

## 认证

大部分接口需要Bearer Token认证：

```
Authorization: Bearer <token>
```

## 核心接口

### 1. 风险检测

#### POST /detect
检测内容是否存在诈骗风险

**请求体：**
```json
{
  "content": "可疑内容",
  "content_type": "text",
  "user_id": "用户ID",
  "user_profile": {
    "user_type": "elderly",
    "age_group": "60+"
  }
}
```

**响应：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "detection_id": "uuid",
    "risk_level": "high",
    "risk_score": 0.85,
    "fraud_type": "刷单返利",
    "confidence": 0.92,
    "analysis": "分析内容...",
    "recommendations": ["建议1", "建议2"],
    "similar_cases": [],
    "action_required": {
      "warning": true,
      "blocking": false,
      "notify_guardian": true
    }
  }
}
```

#### POST /detect/multimodal
多模态检测（文本+图片+音频）

**请求：** FormData
- text: 文本内容
- image: 图片文件（可选）
- audio: 音频文件（可选）

### 2. 智能对话

#### POST /chat
与反诈智能助手对话

**请求体：**
```json
{
  "message": "用户消息",
  "conversation_id": "对话ID",
  "user_id": "用户ID",
  "input_type": "text",
  "stream": false
}
```

**流式响应：**
```
data: {"chunk": "部分内容"}
data: {"chunk": "更多内容"}
data: [DONE]
```

### 3. 知识库

#### POST /knowledge/search
搜索知识库

**请求体：**
```json
{
  "query": "搜索关键词",
  "kb_names": ["fraud_cases"],
  "top_k": 5
}
```

#### POST /knowledge/rag-query
RAG检索增强生成

**请求体：**
```json
{
  "query": "问题",
  "kb_names": ["fraud_cases", "prevention_tips"]
}
```

### 4. 文件上传

#### POST /upload/image
上传图片

**请求：** FormData
- file: 图片文件
- user_id: 用户ID

#### POST /upload/audio
上传音频

**请求：** FormData
- file: 音频文件
- user_id: 用户ID

### 5. 监护人

#### POST /guardian/bind
绑定监护人

**请求体：**
```json
{
  "user_id": "用户ID",
  "guardian_phone": "监护人手机号",
  "guardian_name": "监护人姓名",
  "relation": "关系"
}
```

#### POST /guardian/notify
通知监护人

**请求体：**
```json
{
  "user_id": "用户ID",
  "detection_id": "检测ID",
  "risk_level": "high",
  "summary": "风险摘要"
}
```

### 6. 报告

#### POST /report/generate
生成安全报告

**请求体：**
```json
{
  "user_id": "用户ID",
  "report_type": "weekly",
  "start_date": "2024-01-01",
  "end_date": "2024-01-07"
}
```

### 7. 用户认证

#### POST /auth/register
用户注册

**请求体：**
```json
{
  "phone": "手机号",
  "password": "密码",
  "nickname": "昵称"
}
```

#### POST /auth/login
用户登录

**请求体：**
```json
{
  "phone": "手机号",
  "password": "密码"
}
```

**响应：**
```json
{
  "code": 200,
  "data": {
    "token": "JWT Token",
    "expires_in": 604800
  }
}
```

### 8. 系统管理

#### GET /admin/status
获取系统状态

#### GET /admin/stats
获取统计数据

#### POST /admin/import-data
导入数据到知识库

## 错误码

| 码 | 说明 |
|----|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 限流

- 普通用户：60次/分钟
- VIP用户：120次/分钟

## WebSocket

实时对话使用WebSocket连接：

```javascript
ws = new WebSocket('ws://localhost:8000/ws/chat')
ws.send(JSON.stringify({
  message: '你好',
  user_id: 'xxx'
}))
```
