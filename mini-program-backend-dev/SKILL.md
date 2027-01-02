---
name: mini-program-backend-dev
description: 具有微信小程序后端开发能力的skill
---

# 微信小程序后端开发技能

具有微信小程序后端开发能力的skill，基于微信官方文档生成，涵盖从基础架构到部署运维的完整指南。

## 何时使用此技能

当您需要以下内容时使用此技能：
- 了解微信小程序后端开发的核心概念和架构
- 查询服务端 API 的调用方法和参数规范
- 实现用户认证、支付、消息推送等核心功能
- 配置小程序后台和安全域名
- 学习后端开发的最佳实践和安全规范
- 了解云开发和传统开发的选型建议

## 🎯 核心开发指南

### 基础开发阶段
优先掌握「核心基础文档」与「接口交互文档」，明确通信规范与登录流程，搭建基础后端架构。

#### 微信小程序官方服务端开发文档重点内容
- **服务端 API 总览**：梳理用户认证、支付、消息推送等核心接口分类，明确调用权限与依赖条件
- **基础概念**：讲解小程序与服务端的通信机制、会话管理、access_token 获取与刷新等核心原理
- **接口调用规范**：明确 HTTPS 请求要求、参数格式、签名生成、错误码解析等通用规则

#### 网络请求交互文档重点内容
- **HTTPS 协议要求**：服务器需支持 TLS 1.2 及以下版本，域名不可带端口号、不可用 localhost/127.0.0.1
- **并发限制**：同时最多支持 5 个并发请求，后端需优化接口设计，避免请求拥堵
- **请求方法**：支持 GET、POST、PUT 等多种请求方法，参数可传 Object 或 String
- **Header 限制**：请求 header 不可设置 Referer，需自定义鉴权字段（如 Token）

#### 用户认证与登录体系文档重点内容
- **登录流程**：前端调用 wx.login() 获取临时 code，后端将 code 传入 code2Session 接口，换取用户唯一标识 OpenID、会话密钥 SessionKey
- **自定义登录态**：后端根据 OpenID 和 SessionKey 生成自定义登录态（如 JWT），用于后续接口鉴权
- **安全提示**：SessionKey 需妥善保管，不可泄露给前端；OpenID 需与后端用户账号关联，避免用户身份混乱

#### AccessToken 与接口签名文档重点内容
- **AccessToken 获取**：全局唯一凭证，有效期 2 小时，需后端定时刷新并缓存
- **签名生成**：调用需签名的接口时，需按规则拼接参数、生成签名，确保请求合法性
- **缓存策略**：避免频繁调用接口导致限流，建议使用 Redis 等缓存方案

### 功能开发阶段
按需查阅「核心业务功能文档」，重点关注支付、消息推送等接口的签名验证与回调处理，确保功能合规。

#### 微信支付对接文档重点内容
- **统一下单接口**：后端生成订单信息，调用接口获取 prepay_id，返回给前端发起支付
- **支付回调通知**：接收微信服务器的支付结果通知，验证签名后更新订单状态，确保交易一致性
- **退款接口**：处理订单退款申请，查询退款状态，同步至前端与后端数据库

#### 消息推送文档重点内容
- **模板消息/订阅消息**：实现对用户的精准消息推送（如订单通知、服务提醒）
- **消息模板配置**：需提前在小程序后台配置消息模板
- **接口调用**：后端调用接口时需传入模板 ID、用户 OpenID、消息内容，严格遵循消息发送规范

#### 微信云开发文档重点内容
- **云函数**：在云端运行的代码，支持免鉴权调用微信开放接口，处理后端业务逻辑（如订单处理、用户认证）
- **云数据库**：文档型数据库，支持小程序端与云函数端双向调用，提供可视化管理界面
- **云存储**：用于存储图片、视频等文件，自带 CDN 加速，支持前端直接上传/下载
- **云开发支付**：在云函数内免鉴权、免签名调用微信支付接口，简化对接流程

#### 开发者工具服务端调试文档重点内容
- **接口联调**：配合前端使用开发者工具进行接口调试
- **请求抓包**：使用 Network 面板观察和显示 request 和 socket 的请求情况
- **日志查看**：通过 Console 面板查看错误输出和调试信息
- **真机调试**：在真实设备上进行调试，确保功能正常运行

### 部署上线阶段
完成「小程序后台配置」，严格遵循「安全规范文档」做防护，避免因配置不当导致审核驳回或安全风险。

#### 小程序后台配置文档重点内容
- **安全域名配置**：配置 request 合法域名（后端接口域名）、uploadFile/downloadFile 域名（文件上传下载域名）
- **域名要求**：域名需完成 ICP 备案并启用 HTTPS
- **服务器配置**：配置服务器 URL、Token、EncodingAESKey 等参数
- **接口权限开通**：开通所需的服务端接口权限

#### 后端安全规范文档重点内容
- **接口鉴权**：通过 SessionKey、自定义 Token 等方式验证请求合法性，防止非法调用
- **数据加密**：敏感数据（如用户手机号、支付信息）需加密存储与传输，避免明文泄露
- **防刷限流**：对高频接口设置调用频率限制，抵御恶意请求攻击
- **签名验证**：对微信回调通知进行签名验证，防止伪造请求

#### 性能优化文档重点内容
- **接口请求合并**：减少不必要的网络请求，提升响应速度
- **数据缓存策略**：使用 Redis 等缓存方案，减少数据库查询压力
- **数据库查询优化**：优化 SQL 查询，建立合适的索引，提升查询效率
- **云函数并发控制**：合理控制云函数并发数，避免超时和费用过高

## ⚡ 快速参考

### 常见代码模式

**AccessToken 获取与缓存**：
```javascript
// Node.js 示例
const axios = require('axios');
const redis = require('redis');
const client = redis.createClient();

async function getAccessToken() {
  // 先从缓存获取
  const cachedToken = await client.get('access_token');
  if (cachedToken) {
    return cachedToken;
  }

  // 缓存不存在，重新获取
  const response = await axios.get('https://api.weixin.qq.com/cgi-bin/token', {
    params: {
      grant_type: 'client_credential',
      appid: 'YOUR_APPID',
      secret: 'YOUR_SECRET'
    }
  });

  const accessToken = response.data.access_token;
  const expiresIn = response.data.expires_in;

  // 缓存 token，提前 5 分钟过期
  await client.setex('access_token', expiresIn - 300, accessToken);

  return accessToken;
}
```

**用户登录流程**：
```javascript
// Node.js 示例
const crypto = require('crypto');

async function login(code) {
  // 调用 code2Session 接口
  const response = await axios.get('https://api.weixin.qq.com/sns/jscode2session', {
    params: {
      appid: 'YOUR_APPID',
      secret: 'YOUR_SECRET',
      js_code: code,
      grant_type: 'authorization_code'
    }
  });

  const { openid, session_key } = response.data;

  // 生成自定义登录态（JWT）
  const token = jwt.sign({ openid }, 'YOUR_SECRET_KEY', { expiresIn: '7d' });

  // 保存用户信息到数据库
  await saveUser(openid, session_key);

  return { token, openid };
}
```

**支付回调验证**：
```javascript
// Node.js 示例
const crypto = require('crypto');

function verifyPaymentNotification(data, signature) {
  // 按字典序排序参数
  const sortedParams = Object.keys(data)
    .sort()
    .map(key => `${key}=${data[key]}`)
    .join('&');

  // 拼接商户密钥
  const signString = sortedParams + '&key=YOUR_MCH_KEY';

  // MD5 加密并转为大写
  const calculatedSignature = crypto
    .createHash('md5')
    .update(signString)
    .digest('hex')
    .toUpperCase();

  return calculatedSignature === signature;
}
```

### 核心 API 示例

**网络请求适配**：
```javascript
// 后端接口需要适配小程序的 wx.request 格式
app.post('/api/user/info', (req, res) => {
  // 验证 Token
  const token = req.headers.authorization;
  const user = verifyToken(token);

  if (!user) {
    return res.status(401).json({
      code: 401,
      message: '未授权'
    });
  }

  // 返回用户信息
  res.json({
    code: 0,
    data: {
      openid: user.openid,
      nickname: user.nickname
    }
  });
});
```

**消息推送**：
```javascript
// 发送订阅消息
async function sendSubscribeMessage(openid, templateId, data) {
  const accessToken = await getAccessToken();

  const response = await axios.post(
    `https://api.weixin.qq.com/cgi-bin/message/subscribe/send?access_token=${accessToken}`,
    {
      touser: openid,
      template_id: templateId,
      page: 'pages/index/index',
      data: data,
      miniprogram_state: 'formal'
    }
  );

  return response.data;
}
```

## 📚 参考文档

此技能包含完整的官方文档在 `references/` 目录中：

- **miniprogram.md** - 完整的小程序开发文档，包含框架、API、工具、云开发等所有内容
- **index.md** - 文档索引和目录结构

使用 `view` 命令查看具体的参考文件以获取详细信息。

## 💡 使用建议

### 初学者指南
1. **理解核心概念**：先学习小程序后端的基础架构和通信机制
2. **掌握登录流程**：重点理解用户认证和会话管理
3. **熟悉接口规范**：了解微信服务端 API 的调用规则和签名方法
4. **搭建基础架构**：完成用户体系、接口鉴权等基础功能

### 进阶开发者指南
1. **按需查阅**：根据具体功能需求查阅相关文档
2. **关注安全**：严格遵循安全规范，保护用户数据和接口安全
3. **性能优化**：应用性能优化建议，提升接口响应速度
4. **监控运维**：建立完善的监控和日志系统

### 技术选型建议
1. **云开发模式**：无需搭建服务器，聚焦业务逻辑，适合中小型项目和快速开发
2. **传统开发模式**：灵活扩展服务器能力，适合复杂业务场景和大型项目
3. **混合模式**：核心功能使用云开发，特殊需求使用传统服务器

### 上线前检查
1. **安全域名配置**：确保所有域名已正确配置并启用 HTTPS
2. **接口权限开通**：检查所需的服务端接口权限是否已开通
3. **签名验证**：确保所有需要签名的接口都正确实现签名逻辑
4. **回调处理**：验证支付、消息推送等回调的签名和数据处理逻辑

## 📝 重要提示

- **HTTPS 强制要求**：所有接口必须使用 HTTPS 协议，域名需完成 ICP 备案
- **AccessToken 管理**：定期刷新并缓存，避免频繁调用导致限流
- **SessionKey 保护**：严禁将 SessionKey 返回给前端，必须保存在后端
- **签名验证**：所有微信回调通知必须验证签名，防止伪造请求
- **限流防护**：对高频接口设置调用频率限制，防止恶意攻击
- **错误处理**：正确处理微信接口返回的错误码，提供友好的错误提示
- **日志记录**：记录关键操作和错误信息，便于问题排查和审计

## 更新维护

本技能基于微信官方文档生成，定期更新以保持内容的准确性和完整性。如有文档更新，可重新运行抓取工具获取最新内容。
