# 食品包装印版复用检索深度登记

- 领域：AI/ML - 搜索与推荐
- 规模：小型
- 使用者与场景：印前生产主管查询油墨与刀模兼容的历史印版。

## 功能模块

| 模块 | 使用者动作 | 入口 | 核心文件 | 测试 |
|---|---|---|---|---|
| M1 工单与刀模约束 | 解析工单、介质和印色要求 | `GET /api/module/dieline_intent` | `src/label_lane/dieline_intent/ticket.py` `src/label_lane/dieline_intent/service.py` `src/label_lane/dieline_intent/contracts.py` | `tests/test_dieline_intent.py` |
| M2 印版版本账 | 冻结已登记且有效的胶版修订 | `GET /api/module/plate_editions` | `src/label_lane/plate_editions/freeze.py` `src/label_lane/plate_editions/service.py` `src/label_lane/plate_editions/contracts.py` | `tests/test_plate_editions.py` |
| M3 印色与标签检索 | 融合商品题词、刀模尺寸和印色覆盖三路证据 | `GET /api/module/ink_recall` | `src/label_lane/ink_recall/postings.py` `src/label_lane/ink_recall/service.py` `src/label_lane/ink_recall/contracts.py` | `tests/test_ink_recall.py` |
| M4 机台与材料准入 | 先拦截卷材、食品接触、印位、刀模尺寸和机型不兼容 | `GET /api/module/press_compatibility` | `src/label_lane/press_compatibility/guards.py` `src/label_lane/press_compatibility/service.py` `src/label_lane/press_compatibility/contracts.py` | `tests/test_press_compatibility.py` |
| M5 换线与复用成本 | 按色组前序、库位和启印废料计算代价 | `GET /api/module/setup_estimate` | `src/label_lane/setup_estimate/economics.py` `src/label_lane/setup_estimate/service.py` `src/label_lane/setup_estimate/contracts.py` | `tests/test_setup_estimate.py` |
| M6 复用推荐与生产复核 | 对比重制成本并输出复用建议、分数拆解与未入选账 | `GET /api/module/plate_release` | `src/label_lane/plate_release/shortlist.py` `src/label_lane/plate_release/service.py` `src/label_lane/plate_release/contracts.py` | `tests/test_plate_release.py` |

## 陷阱登记

| TRAP | 现象 | 朴素实现会怎样 | 本项目处理 | 处理位置 | 测试 |
|---|---|---|---|---|---|
| TRAP-42 | 晚登记的印版修订实际生效早于登记 | 按生效时间直接读取会穿越采购审批记录 | 冻结条件同时核验生效日和登记日 | `src/label_lane/plate_editions/freeze.py` | `tests/test_plate_editions.py::test_late_filing_cannot_replace_known_plate` |
| TRAP-25 | 同版次印版卡出现两份不同内容 | 依赖值覆盖顺序会把冲突混入推荐 | 同主体同版次内容冲突隔离 | `src/label_lane/plate_editions/freeze.py` | `tests/test_plate_editions.py::test_conflicting_same_revision_is_quarantined` |
| TRAP-50 | 印色覆盖和文档分数尺度不同 | 直接相加由数值更大的渠道支配 | 在渠道内排名，再融合倒数秩 | `src/label_lane/ink_recall/postings.py` | `tests/test_ink_recall.py::test_reciprocal_rank_fusion_is_invariant_to_scale` |
| TRAP-53 | 同一工单单条处理与混批可能互相影响 | 用跨工单统计量会改变候选分数 | 统计仅依据当前工单的冻结版库 | `src/label_lane/plate_release/shortlist.py` | `tests/test_plate_release.py::test_unrelated_workorder_does_not_change_first_result` |
| TRAP-43 | 无标注交付候选或所有候选均不合规 | 空集合仍落入复用流程 | 空结果显式转为重制或复核 | `src/label_lane/plate_release/shortlist.py` | `tests/test_plate_release.py::test_no_eligible_candidate_returns_a_review_action` |
