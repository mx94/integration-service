# integration-service

统一第三方平台集成服务。

## 当前路由：

### Coze

- POST /api/integration/coze/chat

> workflow 代理 Hermes Agent 到豆包，语音控制服务器

## 设计原则：
- 第一层按 provider 拆分：coze / dify / lark / github
- 第二层按 capability 或 event type 拆分：chat / webhook / events / bot ...
