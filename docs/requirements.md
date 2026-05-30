# Vladimir's Cabin — 需求文档

> 旅游账单 + 棋牌计分器 微信小程序后台

---

## 1. 项目概述

Vladimir's Cabin 是一个结合**旅游账单分摊**与**棋牌输赢计分**的微信小程序后台。用户在旅途中可以开启一个账单，记录各类消费以及棋牌游戏的输赢情况，账单结束时系统自动计算最小转账方案，帮助用户快速完成结算。

**技术栈：** FastAPI + SQLAlchemy 2.0 (async) + MySQL + JWT

---

## 2. 核心功能

### 2.1 账单管理

| 功能 | 描述 |
|------|------|
| 创建账单 | 用户创建账单，设置标题，邀请多人参与 |
| 账单状态 | `active`（进行中）/ `closed`（已结束），结束后不可新增记录 |
| 编辑权限权限 | `Admin Only`（仅管理员可编辑）/ `All`（所有人可编辑） |
| 成员管理 | 支持添加/移除参与成员 |
| 账单列表 | 查看用户参与的所有账单，按时间排序 |

### 2.2 消费记录

| 类别 | 示例 |
|------|------|
| `FOOD` 美食 | 聚餐、小吃、饮品 |
| `ACCOMMODATION` 住宿 | 酒店、民宿 |
| `TRANSPORT` 交通 | 机票、火车票、打车、加油 |
| `TICKET` 门票 | 景点门票、演出票 |
| `OTHER` 其他 | 其他 |

- 每条消费记录包含：金额、付款人、分摊参与者、备注
- 支持**选择部分成员参与**（非全员分摊）
- 分摊方式：均摊（默认）

### 2.3 棋牌计分

支持三种棋牌游戏：

| 游戏 | 英文标识 |
|------|----------|
| 麻将 | `MAHJONG` |
| 德州扑克 | `TEXAS_HOLDEM` |
| 干瞪眼 | `GAN_DENG_YAN` |

- 一条棋牌记录代表一场游戏局（如"今晚麻将"）
- 一场游戏局下包含**多个轮次**（round），每轮记录谁输给谁多少钱
- 支持选择**部分成员参与**该场游戏

### 2.4 账单总览

- 查看每个人的 **总支出**（实际掏了多少钱）
- 查看每个人的 **总消费**（应该承担多少钱）
- 查看每个人的 **净余额**（正数=应收回，负数=应支付）

### 2.5 结算方案

账单结束后，系统基于所有人的净余额，计算 **最少转账次数方案**：

```
示例:
  张三净余额: +300 (应收回300)
  李四净余额: -100 (应支付100)
  王五净余额: -200 (应支付200)

  方案:
    王五 → 张三 转 200
    李四 → 张三 转 100
```

> 总共 2 笔转账即可完成清算，而非 3 笔（避免李四→王五→张三的冗余链路）。

---

## 3. 数据模型设计

### 3.1 ER 图

```
┌──────────────┐       ┌──────────────────┐
│     User     │       │      Bill        │
│──────────────│       │──────────────────│
│ id           │◄──┐   │ id               │
│ openid       │   │   │ title            │
│ nickname     │   │   │ status           │
│ avatar_url   │   │   │ creator_id ──────│──→ User
│ created_at   │   │   │ created_at       │
│ updated_at   │   │   │ updated_at       │
└──────────────┘   │   │ ended_at         │
                   │   └────────┬─────────┘
                   │            │ 1
      ┌────────────┼────────────┼─────── 多对多
      │            │            │ N
      │   ┌────────┴────────┐   │
      │   │  BillMember     │   │
      │   │─────────────────│   │
      │   │ bill_id    ─────│───┘
      │   │ user_id    ─────│───→ User
      │   │ joined_at       │
      │   └─────────────────┘
      │
      │   ┌──────────────────────────────────────┐
      │   │           BillRecord                 │  (消费 / 游戏)
      │   │──────────────────────────────────────│
      │   │ id                                   │
      │   │ bill_id                       ───────│──→ Bill
      │   │ type (EXPENSE / GAME)                │
      │   │ category (enum)                      │
      │   │ title                                │
      │   │ note                                 │
      │   │ total_amount (消费总额, 可为空)        │
      │   │ payer_id (付款人, 仅消费, 可为空) ─────│──→ User
      │   │ game_data (JSON, 仅游戏, 可为空)       │
      │   │ creator_id                    ───────│──→ User
      │   │ created_at                           │
      │   └──────────┬───────────────────────────┘
      │              │ 1
      │              │ N
      │   ┌──────────┴───────────────────┐
      │   │    RecordParticipant         │
      │   │──────────────────────────────│
      │   │ id                           │
      │   │ record_id             ───────│──→ BillRecord
      │   │ user_id               ───────│──→ User
      │   │ amount (金额, 正数)            │
      │   │ status (INCOME / EXPENSE)    │  ← 收/支 方向
      │   └──────────────────────────────┘
      │
      └── (所有表均通过 user_id 关联到 User)
```

### 3.2 表结构说明

| 表名 | 用途 | 关键字段 |
|------|------|----------|
| `users` | 微信小程序用户 | openid, nickname |
| `bills` | 账单主体 | title, status, creator_id |
| `bill_members` | 账单-用户 多对多 | bill_id, user_id |
| `bill_records` | 账单明细（消费/游戏） | type, category, total_amount, payer_id, game_data(JSON) |
| `record_participants` | 明细-参与者 + 金额方向 | record_id, user_id, amount, status(INCOME/EXPENSE) |

### 3.3 枚举定义 (`app/constants.py`)

```python
from enum import StrEnum

class BillStatus(StrEnum):
    ACTIVE = "active"
    CLOSED = "closed"

class RecordType(StrEnum):
    EXPENSE = "expense"
    GAME = "game"

class ExpenseCategory(StrEnum):
    FOOD = "food"
    ACCOMMODATION = "accommodation"
    TRANSPORT = "transport"
    TICKET = "ticket"

class GameType(StrEnum):
    MAHJONG = "mahjong"
    TEXAS_HOLDEM = "texas_holdem"
    GAN_DENG_YAN = "gan_deng_yan"

class ParticipantStatus(StrEnum):
    INCOME = "income"    # 收（应收回 / 已赢取）
    EXPENSE = "expense"  # 支（应支付 / 已输掉）
```

---

## 4. API 设计

### 4.1 路由规划

所有接口前缀 `/api/v1/`，需要认证的接口携带 `Authorization: Bearer <token>`。

| 模块 | 文件 | 说明 |
|------|------|------|
| 用户 | `routers/auth.py` | 微信登录、获取用户信息 |
| 账单 | `routers/bills.py` | CRUD + 成员管理 + 结束账单 |
| 消费记录 | `routers/expenses.py` | 消费记录 CRUD（嵌套在账单下） |
| 游戏记录 | `routers/games.py` | 游戏记录 CRUD（轮次通过 game_data JSON 管理） |
| 结算 | `routers/settlements.py` | 账单总览 + 转账方案 |

### 4.2 接口清单

#### 4.2.1 用户模块

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/v1/auth/wechat-login` | 微信登录（code → token） |
| `GET` | `/api/v1/users/me` | 获取当前用户信息 |

#### 4.2.2 账单模块

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/v1/bills` | 创建账单 |
| `GET` | `/api/v1/bills` | 我的账单列表（分页） |
| `GET` | `/api/v1/bills/{bill_id}` | 账单详情（含成员列表） |
| `PATCH` | `/api/v1/bills/{bill_id}` | 更新账单信息 |
| `DELETE` | `/api/v1/bills/{bill_id}` | 删除账单 |
| `POST` | `/api/v1/bills/{bill_id}/members` | 添加成员 |
| `DELETE` | `/api/v1/bills/{bill_id}/members/{user_id}` | 移除成员 |
| `POST` | `/api/v1/bills/{bill_id}/close` | 结束账单 |

#### 4.2.3 消费记录模块

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/v1/bills/{bill_id}/expenses` | 添加消费记录 |
| `GET` | `/api/v1/bills/{bill_id}/expenses` | 消费记录列表 |
| `GET` | `/api/v1/bills/{bill_id}/expenses/{record_id}` | 消费记录详情 |
| `PATCH` | `/api/v1/bills/{bill_id}/expenses/{record_id}` | 更新消费记录 |
| `DELETE` | `/api/v1/bills/{bill_id}/expenses/{record_id}` | 删除消费记录 |

#### 4.2.4 游戏记录模块

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/v1/bills/{bill_id}/games` | 添加游戏记录（含 game_data JSON） |
| `GET` | `/api/v1/bills/{bill_id}/games` | 游戏记录列表 |
| `GET` | `/api/v1/bills/{bill_id}/games/{record_id}` | 游戏详情（含 game_data 完整轮次） |
| `PATCH` | `/api/v1/bills/{bill_id}/games/{record_id}` | 更新游戏记录（可整体替换 game_data） |
| `DELETE` | `/api/v1/bills/{bill_id}/games/{record_id}` | 删除游戏记录 |

#### 4.2.5 结算模块

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/v1/bills/{bill_id}/summary` | 账单总览（每人收支汇总） |
| `GET` | `/api/v1/bills/{bill_id}/settlement` | 最少转账方案 |

---

## 5. 核心业务逻辑

### 5.1 消费记录创建流程

```
1. 验证 bill 状态为 active
2. 验证 payer_id 和 participants 均为 bill 成员
3. 创建 BillRecord（type=EXPENSE, category=指定类别, total_amount, payer_id）
4. 为每个 participant 创建 RecordParticipant：
   - participant == payer: amount = total_amount - share, status = INCOME
     （付款人垫付总额，扣除自身分摊后为应收款）
   - participant != payer: amount = share, status = EXPENSE
     （非付款人应付自身分摊金额）
   - share = total_amount / 参与人数（默认均摊）
```

### 5.2 游戏记录创建流程

```
1. 验证 bill 状态为 active
2. 验证 participants 均为 bill 成员
3. 创建 BillRecord（type=GAME, category=指定游戏类型, game_data=轮次JSON）
4. 根据 game_data 计算每个参与者的净输赢，创建 RecordParticipant：
   - net > 0（赢家）: amount = net, status = INCOME
   - net < 0（输家）: amount = |net|, status = EXPENSE
```

### 5.3 游戏轮次 JSON 格式

游戏轮次数据以 JSON 格式存储在 `BillRecord.game_data` 字段中：

```json
{
  "game_type": "mahjong",
  "rounds": [
    {
      "round_number": 1,
      "transactions": [
        { "user_id": 2,  "amount": 50 },
        { "user_id": 3,  "amount": 30 },
        { "user_id": 4,  "amount": 20 }
      ]
    },
    {
      "round_number": 2,
      "transactions": [
        { "user_id": 1,  "amount": 40 },
        { "user_id": 2,  "amount": 10 }
      ]
    }
  ]
}
```

> 前端负责维护 game_data 的完整 JSON，提交时整体替换。后端根据 game_data 自动计算每个参与者的净输赢并更新 RecordParticipant。

### 5.4 账单总览计算

基于 `RecordParticipant` 表直接汇总，无需关联多表：

| 指标 | 计算公式 |
|------|----------|
| **总应收** | SUM(RecordParticipant.amount WHERE status=INCOME) |
| **总应付** | SUM(RecordParticipant.amount WHERE status=EXPENSE) |
| **净余额** | 总应收 - 总应付 |

```
net_balance[user] = SUM(amount WHERE status='income')
                  - SUM(amount WHERE status='expense')

净余额 > 0 → 应收回
净余额 < 0 → 应支付
净余额 = 0 → 已结清
```

> 简化后的优势：净余额计算只需查询 `record_participants` 一张表，无需关联 expense_details / game_transactions 等多表。

### 5.5 最少转账方案算法

采用**贪心匹配**算法（最小化转账次数）：

```
输入: net_balances = {user_id: net_amount, ...}

1. 过滤 net_amount == 0 的用户（无需参与结算）
2. 将用户分为两组：
   - creditors: net_amount > 0（应收款方），按金额降序
   - debtors: net_amount < 0（应付款方），按金额绝对值降序
3. while debtors 非空:
     a. 取最大债权人 c 和最大债务人 d
     b. settle_amount = min(c.amount, |d.amount|)
     c. 生成转账方案: d → c 转 settle_amount
     d. 更新 c.amount -= settle_amount, d.amount += settle_amount
     e. 若 c.amount == 0，从 creditors 移除
     f. 若 d.amount == 0，从 debtors 移除
4. 返回转账方案列表

时间复杂度: O(n log n)，n 为参与人数
```

示例：

```
输入:
  张三: +300, 李四: -100, 王五: -200

执行:
  creditors: [张三(+300)]
  debtors:   [王五(-200), 李四(-100)]

  第1轮: 王五 → 张三 转 200
    → 张三剩余 +100, 王五结清

  第2轮: 李四 → 张三 转 100
    → 张三结清, 李四结清

结果:
  [
    { "from": "王五", "to": "张三", "amount": 200 },
    { "from": "李四", "to": "张三", "amount": 100 }
  ]
```

---

## 6. 非功能性需求

### 6.1 安全性
- 所有接口（除登录）需 JWT 认证
- 用户只能操作自己参与的账单
- 账单结束后不可新增/修改/删除记录

### 6.2 数据一致性
- 使用 `@transactional` 装饰器确保写操作的事务性
- 删除账单时级联删除所有关联数据

### 6.3 响应格式

统一使用标准信封：

```json
{
  "code": 0,
  "message": "ok",
  "data": { ... }
}
```

分页响应：

```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "items": [...],
    "total": 42,
    "page": 1,
    "page_size": 20
  }
}
```

### 6.4 错误码规范

| code | 含义 |
|------|------|
| 0 | 成功 |
| -1 | 通用错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 400 | 参数校验失败 |

---

## 7. 开发计划（建议）

| 阶段 | 内容 | 涉及文件 |
|------|------|----------|
| Phase 1 | 用户模块（已有基础） | `models/user.py`, `routers/auth.py` |
| Phase 2 | 账单模块（CRUD + 成员管理） | `models/bill.py`, `crud/bill.py`, `services/bill_service.py`, `routers/bills.py` |
| Phase 3 | 消费记录模块 | `models/expense.py`, `crud/expense.py`, `services/expense_service.py`, `routers/expenses.py` |
| Phase 4 | 游戏记录模块（含轮次） | `models/game.py`, `crud/game.py`, `services/game_service.py`, `routers/games.py` |
| Phase 5 | 结算模块（总览 + 转账方案） | `services/settlement_service.py`, `routers/settlements.py` |
| Phase 6 | 常量定义 | `constants.py` |
