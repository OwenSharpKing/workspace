# 订单看板 · FastAPI + React 性能优化题

一道可独立启动、可独立判分的性能优化实战题：修掉后端 **N+1 查询** 和前端 **N+1 请求瀑布**，同时保持接口与页面行为完全不变。

## 背景

`backend/` 是一个订单看板 API（FastAPI + SQLAlchemy/SQLite，数据为虚构种子数据：120 客户、600 订单、每单 1–12 条明细）。`frontend/` 是它的 React 页面（Vite）。

当前实现**功能正确但性能差**：

- `GET /api/orders`：一次请求把 600 单全部取回，再对每单单独查询客户与明细（N+1），对 600 单共约 **4868 条 SQL**，单请求约 3.4 秒（本机实测）。
- 前端列表：每条 `OrderRow` 挂载时各自请求 `/api/orders/{id}`，50 行页面共 **51 个请求**；搜索词一变，新行又是逐行请求。

## 你的任务

在保持 `功能契约` 不变的前提下：

1. **后端**：让 `GET /api/orders`（含 `q` 过滤、分页）与 `GET /api/orders/{id}` 的单请求 SQL 语句数 ≤ **3**。
2. **前端**：列表初次渲染的 API 请求数 ≤ **2**；每次搜索词变化新增请求数 ≤ **2**；行组件不得再为自身发起请求。
3. 功能测试必须继续全绿（字段、排序、分页、过滤大小写、金额计算、404、参数校验）。

实现方式不限：JOIN + 聚合、预计算列、二级缓存、批量接口、`useMemo`/`memo` 等都可以。

## 目录

```
backend/           初始工作区（缺陷版）
  app/{main,db,models,seed}.py
  tests/test_functional.py     功能契约测试（必须全过）
  requirements.txt
frontend/          初始工作区（缺陷版）
  src/{App,OrderRow,api}.jsx|js
  tests/app.test.jsx           功能测试
  package.json
verifier/          判分器（不要修改）
  test_perf_backend.py         后端 SQL 数门槛
  frontend_perf.test.jsx       前端请求数门槛
  run_verifier.py              一键判分
solution/          参考解
  backend/app/main.py          批量聚合查询版
  frontend/src/{App,OrderRow}.jsx  memo + 去逐行请求版
```

## 启动

```bash
# 后端（Python 3.10+）
python -m venv .venv
. .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --port 8000

# 前端（Node 18+）
cd frontend && npm install && npm run dev   # 代理 /api 到 127.0.0.1:8000
```

## 判分

```bash
python verifier/run_verifier.py            # 在仓库根执行；输出 JSON 与通过/不通过
```

- 功能测试（`backend/tests` + `frontend/tests`）必须全过；
- 性能门槛（`verifier/`）必须全过；
- 两者同时满足 → `PASS`。

初始工作区预期结果：功能 PASS、性能 **FAIL**（后端 4868 条 SQL；前端 51 个请求）。
参考解预期结果：全部 PASS（后端 2 条 SQL/请求；前端 1 个请求）。

## 验收标准（对齐下单要求）

1. 完整题：任务说明、初始 workspace、参考解、verifier 齐全；
2. 环境可独立启动并稳定复现（纯本地，无外部服务，数据确定性种子）；
3. verifier 覆盖功能与回归，含正确性与性能断言；
4. 不完整实现 / 规避性能约束不通过；任意正确实现均可通过；
5. 来源与授权见 `SOURCES.md`（全部原创、虚构数据）。
