# 食品包装印版复用检索

印前生产主管用它查询油墨与刀模兼容的历史印版。版次冻结与材料过滤，模板文本召回，换线准备和版辊复用成本排序。内置单据为确定性模拟数据，包含常规单据、边界单据和零结果单据。

```sh
docker compose up --build -d
docker compose exec -T app python -m label_lane.cli replay normal
docker compose exec -T app python -m label_lane.cli inspect ink_recall --case edge
docker compose exec -T app pytest -q
```

提供命令行及 HTTP 接口。 `http://127.0.0.1:18240/docs` 可查看离线接口索引，`/openapi.json` 提供完整接口描述。

- `GET /api/replay/normal` 回放默认单据。`edge` 和 `empty` 分别用于验证异常和零结果。
- `GET /api/module/<模块目录名>` 返回模块证据。通过 `case_key` 指定样例。
- `POST /api/run` 接受与 `sample_data/cases.json` 任一单据同形的 JSON。
- `GET /api/export/normal.csv` 导出候选，`.json` 下载全链路证据，`.jsonl` 导出逐项决策。

[业务规格](docs/SPEC.md) · [模块与回归清单](docs/DEPTH.md)
