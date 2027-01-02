# 测试数据生成

**版本**: v2.0
**触发时机**: 测试用例评审通过后，开始执行前

---

## 这个模块做什么

测试用例写完后，执行之前，需要准备对应的数据。这个模块负责三件事：

1. 看用例清单，列出每条用例需要什么数据
2. 生成数据准备脚本（SQL / Shell / Python 三选一）
3. 生成对应的清理脚本，测试完把数据删掉

---

## 什么时候用

| 场景 | 是否使用 |
|------|---------|
| 用例评审完成，准备执行 | 必须 |
| 用例不依赖预置数据 | 跳过 |
| 测试环境已有足够数据 | 跳过 |

---

## 数据分类

先理清要造什么数据，分四类：

| 类别 | 说明 | 典型例子 |
|------|------|---------|
| 基础数据 | 系统运行必需 | 用户账号、角色、权限配置 |
| 业务数据 | 测试功能用 | 订单、商品、课程、错题 |
| 边界数据 | 测极限和异常 | 超长文本、超大文件、空值 |
| 安全数据 | 测注入和攻击 | SQL注入字符串、XSS脚本 |

理清类别后，再排一下创建顺序——先有用户才能建订单，先有分类才能建商品。

---

## 数据设计示例

以电商后台为例，数据设计文档这样写：

```markdown
# 测试数据设计

## 账号清单
| 账号 | 密码 | 角色 | 用途 |
|------|------|------|------|
| buyer_01 | P@ssw0rd | 普通买家 | 下单流程 |
| buyer_02 | P@ssw0rd | 普通买家 | 退款流程 |
| seller_01 | P@ssw0rd | 商家 | 商品管理 |
| admin_01 | Adm1n@2026 | 管理员 | 后台管理 |

## 商品数据
| 商品名 | 分类 | 价格 | 库存 | 用途 |
|--------|------|------|------|------|
| 测试手机 | 电子产品 | 2999.00 | 100 | 正常下单 |
| 测试耳机 | 电子产品 | 199.00 | 50 | 低价商品测试 |
| 缺货商品 | 电子产品 | 999.00 | 0 | 库存为0场景 |

## 边界数据
| 类型 | 值 | 用途 |
|------|-----|------|
| 超长商品名 | 200字符字符串 | 名称长度校验 |
| 价格为0 | 0.00 | 零元购场景 |
| 负数库存 | -5 | 库存负数校验 |
| XSS注入 | `<img src=x onerror=alert(1)>` | 输入过滤测试 |
```

---

## 生成脚本

根据环境选择一种方式生成数据。

### SQL 方式（直连数据库）

```sql
-- setup_test_data.sql
-- 使用前确认连接的是测试库

-- 清理已有测试数据（按依赖倒序删除）
DELETE FROM orders WHERE buyer_id IN (SELECT id FROM users WHERE username LIKE 'buyer_%');
DELETE FROM products WHERE name LIKE '测试%';
DELETE FROM users WHERE username LIKE '%_%' AND username NOT IN ('admin');

-- 插入用户
INSERT INTO users (username, password_hash, role, status) VALUES
('buyer_01', SHA2('P@ssw0rd', 256), 'buyer', 'active'),
('buyer_02', SHA2('P@ssw0rd', 256), 'buyer', 'active'),
('seller_01', SHA2('P@ssw0rd', 256), 'seller', 'active'),
('admin_01', SHA2('Adm1n@2026', 256), 'admin', 'active');

-- 插入商品
INSERT INTO products (name, category, price, stock) VALUES
('测试手机', 'electronics', 2999.00, 100),
('测试耳机', 'electronics', 199.00, 50),
('缺货商品', 'electronics', 999.00, 0);
```

### API 方式（Shell 脚本）

```bash
#!/bin/bash
# setup_via_api.sh
# 通过接口造数据，适合没有数据库直连权限的场景

API="http://test-server:8080/api/v2"

# 创建用户
curl -s -X POST "$API/accounts" \
  -H "Content-Type: application/json" \
  -d '{"username":"buyer_01","password":"P@ssw01","role":"buyer"}'

curl -s -X POST "$API/accounts" \
  -H "Content-Type: application/json" \
  -d '{"username":"seller_01","password":"P@ssw01","role":"seller"}'

# 创建商品
curl -s -X POST "$API/products" \
  -H "Content-Type: application/json" \
  -d '{"name":"测试手机","category":"electronics","price":2999,"stock":100}'
```

### Python 方式（批量生成）

```python
#!/usr/bin/env python3
# bulk_data_gen.py
# 适合需要生成大量随机数据的场景

import requests
import random
import string

API = "http://test-server:8080/api/v2"

def make_random_name(prefix="item", length=8):
    suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
    return f"{prefix}_{suffix}"

def create_accounts(n=5):
    for i in range(n):
        resp = requests.post(f"{API}/accounts", json={
            "username": f"buyer_{i+1:03d}",
            "password": "P@ssw01",
            "role": "buyer"
        })
        print(f"账号 {i+1}: {resp.status_code}")

def create_products(n=20):
    categories = ["electronics", "clothing", "food", "books"]
    for i in range(n):
        resp = requests.post(f"{API}/products", json={
            "name": make_random_name("product"),
            "category": random.choice(categories),
            "price": round(random.uniform(10, 5000), 2),
            "stock": random.randint(0, 200)
        })
        print(f"商品 {i+1}: {resp.status_code}")

if __name__ == "__main__":
    create_accounts(5)
    create_products(20)
```

---

## 清理脚本

测试跑完记得清理，避免脏数据影响下一轮。

```python
#!/usr/bin/env python3
# cleanup_test_data.py

import requests

API = "http://test-server:8080/api/v2"

def cleanup():
    # 先删业务数据
    resp = requests.get(f"{API}/orders")
    for order in resp.json():
        if order.get("buyer_id"):
            requests.delete(f"{API}/orders/{order['id']}")

    # 再删基础数据
    resp = requests.get(f"{API}/products")
    for p in resp.json():
        if p["name"].startswith("测试") or p["name"].startswith("product_"):
            requests.delete(f"{API}/products/{p['id']}")

    resp = requests.get(f"{API}/accounts")
    for u in resp.json():
        if u["username"].startswith("buyer_") or u["username"].startswith("seller_"):
            requests.delete(f"{API}/accounts/{u['id']}")

    print("清理完成")

if __name__ == "__main__":
    cleanup()
```

---

## 输出文件

| 文件名 | 内容 |
|--------|------|
| `data_design.md` | 数据设计文档，列出需要什么数据 |
| `data_setup.sql` | SQL 导入脚本 |
| `data_setup.sh` | API 调用脚本 |
| `data_gen.py` | Python 批量生成脚本 |
| `data_cleanup.py` | 清理脚本 |

三个设置脚本选一个用，清理脚本必须生成。

---

## 经验建议

1. **测试数据必须带标识**——用户名加 `buyer_` 前缀、商品名加 `测试` 前缀，清理的时候好过滤
2. **删除顺序和创建顺序相反**——先删订单再删商品，先删商品再删用户，否则外键约束会报错
3. **不要用生产数据**——脱敏数据也不行，万一泄露责任大，全部用虚构数据
4. **边界数据单独造**——超长文本、特殊字符、空值这些单独准备，不要混在正常数据里
5. **脚本加幂等性**——每次跑之前先清理，避免重复执行导致数据翻倍

---

## 配合关系

- 上游：testcase-skills 出完用例后触发
- 下游：UI-skills 和 api-skills 执行测试时用到这些数据
