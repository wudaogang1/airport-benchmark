# Airport Benchmark · 机场测速数据库

[下载 SQLite 数据库](https://github.com/wudaogang1/airport-benchmark/releases/latest/download/airport.sqlite) · [测速汇总](data/measurements.csv) · [逐次请求](data/https_trials.csv) · [平台可达性](data/availability.csv) · [测试方法](METHODS.md) · [提交记录](CONTRIBUTING.md)

## 12 月 24 日实测 · 免费节点只测一次，能选对吗？

如果只看第一轮，我会选 **SS 152**。它用 1,437 毫秒拿到响应，比 SS 015 快了 367 毫秒。再测两轮，SS 152 都没通过，**SS 015 是唯一三轮全过的线路**。

| 节点 | 第 1 轮 | 第 2 轮 | 第 3 轮 | 通过次数 | 5 MB 下载 |
|---|---:|---:|---:|---:|---:|
| SS 152 | **1,437 ms** | 未通过 | 未通过 | 1/3 | 未测 |
| SS 160 | 2,616 ms | 1,667 ms | 未通过 | 2/3 | 未完成 |
| SS 015 | 1,804 ms | 3,325 ms | 3,141 ms | **3/3** | 4.58 Mbps |
| SS 014 | 4,321 ms | 未通过 | 2,689 ms | 2/3 | 3.67 Mbps |
| SS 010 | 未通过 | 未通过 | 1,659 ms | 1/3 | 未测 |
| SS 011 | 未通过 | 未通过 | **1,345 ms** | 1/3 | 未测 |

2026 年 12 月 24 日北京时间 23:17，取 SellVPN 免费订阅中排在最前面的 6 条线路。每条发 3 次 HTTPS 请求，7 秒内收到 HTTP 204 算通过。**18 次请求通过 10 次**，6 条线路都至少通过了一次。这里只观察了一个时段，无法据此估算全部 153 个节点的可用率。

[阅读完整实测与下载结果](reports/2026-12-24-free-nodes.md) · [核对 18 次请求](data/https_trials.csv) · [SellVPN 免费订阅说明](https://sellvpn.net/free/) · [FlClash 桌面版导入教程](https://sellvpn.net/blog/flclash/)

## 下载快，网页响应也快吗？

同一轮杏花云测试中，日本组下载最快，香港组的 HTTPS 请求延迟最低。美国组下载比香港组快，典型请求耗时却约为香港组的 2.7 倍。

| 地区 | 节点数 | 组内平均下载 | HTTPS 请求延迟中位数 |
|---|---:|---:|---:|
| 香港 | 5 | 21.07 MB/s | 415 ms |
| 日本 | 5 | 40.97 MB/s | 529 ms |
| 美国 | 5 | 28.74 MB/s | 1,131 ms |

2026-10-10 19:15，北京时间，广西移动 2 Gbps。原文只列出三组。完整测试的 21 条节点中有 20 条返回请求延迟，缺失值所属分组未披露。[来源与测试环境](https://sellvpn.net/posts/xinghuayun-review-2026/)

## 历史索引

2026 年 5 月 2 日至 12 月 24 日，共收录 18 条测速汇总和 2 条平台访问记录。新增的 18 次 HTTPS 请求是其中 6 条汇总的明细。

| 服务 | 记录日期 | 可以查到什么 |
|---|---|---|
| [极速123](https://sellvpn.net/posts/jisu123-review-2026/) | 05-02 | 两条香港线路各发 5 个探测包，分别丢 2 个和 0 个 |
| [光年梯](https://sellvpn.net/posts/guangnianti-review-2026/) | 10-08、11-04 | 两次不同地区的客户端测速 |
| [杏花云](https://sellvpn.net/posts/xinghuayun-review-2026/) | 10-10 | 三个地区的下载均速和请求延迟 |
| [网际快车](https://sellvpn.net/posts/wangjikuai-review-2026/) | 11-04、12-06 | 家宽单次上下行读数，另有[平台访问测试](https://jichangceshi.com/posts/wangjikuaiche) |
| [山水云](https://sellvpn.net/posts/shanshuiyun-review-2026/) | 11-19、11-20 | 第三方单日和近 30 天可用率，统计口径不同 |
| [小明Cloud](https://sellvpn.net/posts/xiaomingcloud-review-2026/) | 12-03、12-05 | 两次随机抽测，其中一次触及探针上限 |
| [SellVPN 免费订阅](reports/2026-12-24-free-nodes.md) | 12-24 | 6 条线路各测 3 轮，另选 3 条测试 5 MB 下载 |

[首期分析 · 如何判断稳定性](reports/2026-12.md) · [下载空白采样表](templates/field-log.csv)

## 本地查询

下载发布版的 airport.sqlite，或在仓库根目录运行下面的命令。构建使用 Python 3.9 及以上版本，仅依赖标准库，无需联网。查询示例使用 SQLite 命令行。

```sh
python3 -m unittest -v
python3 build.py
sqlite3 -header -column airport.sqlite "SELECT date,provider,region,download_mbps,latency_type,latency_ms,loss_pct FROM history ORDER BY date,id;"
```

按节点核对本期的通过次数、成功请求中位耗时和下载速度。

```sql
SELECT t.node, COUNT(t.elapsed_ms) AS passed, COUNT(*) AS attempts,
       h.latency_ms AS median_ms, h.download_mbps
FROM https_trials AS t JOIN history AS h ON h.id = t.measurement_id
WHERE h.id BETWEEN '013' AND '018'
GROUP BY h.id, t.node, h.latency_ms, h.download_mbps
ORDER BY passed DESC, median_ms;
```

查找有明确观测窗口的可用率记录。

```sql
SELECT provider, date, environment, window, availability_pct, source
FROM history WHERE availability_pct IS NOT NULL;
```

## 来源和引用

本项目由 SellVPN 整理。记录 001–012 摘自公开评测，部分读数来自用户截图及第三方平台。记录 013–018 是项目方对自己收录的第三方免费节点所做的实测。来源站可能包含商业推广。各批次测试条件不同，数据不用于跨服务排名。

引用时请写明版本、记录 ID、日期及测试环境，并保留原始出处。例如“Airport Benchmark v0.1.0，记录 004–006，2026-10-10 广西移动，SpeedCentre+”。如发现数据错误，请通过 [Issues](https://github.com/wudaogang1/airport-benchmark/issues) 提供公开出处和需要更正的字段。

程序采用 [MIT 许可](LICENSE)。数据表整理与原创文档采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，限整理者享有权利的部分。原站文章、图片及商标归各自权利人所有。
