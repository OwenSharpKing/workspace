# 参考解说明

## 后端（solution/backend/app/main.py）
- 列表接口：JOIN 客户 + LEFT JOIN 明细 + GROUP BY 聚合，`q` 过滤与分页下推 SQL；
  另用一条 `COUNT(*)` 子查询拿过滤后总数 → 每请求 **2 条 SQL**（初始 4868 条）。
- 详情接口：一条 JOIN 拿订单+客户，一条拿明细 → 每请求 **2 条 SQL**（初始 4 条）。
- 行为完全一致：字段、排序（created_at desc, id desc）、分页、大小写不敏感过滤、金额两位小数、404、参数校验（422）。

## 前端（solution/frontend/src/）
- `OrderRow` 只从列表 payload 渲染并 `memo` 包装，不再为每行发请求（初始 51 请求 → 1 请求）。
- `App` 用 `useMemo` 做本地过滤，搜索词变化只触发 1 次列表请求。
- 保留功能测试兼容：输入框 aria-label、行 data-testid、金额格式不变。

## 验证
- 初始 workspace：功能全过、性能门槛全败（预期）。
- 参考解：`python verifier/run_verifier.py` 输出 `"verdict": "PASS"`。
- 判分不依赖实现方式：任何满足「SQL ≤3/请求、前端初始 ≤2 请求、每次搜索新增 ≤2 请求且功能不变」的实现都会通过。
