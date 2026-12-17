# Airport Benchmark · 机场测速数据库

[下载 SQLite 数据库](https://github.com/wudaogang1/airport-benchmark/releases/latest/download/airport.sqlite) · [浏览测速 CSV](data/measurements.csv) · [平台可达性 CSV](data/availability.csv) · [测试方法](METHODS.md) · [提交记录](CONTRIBUTING.md)

**首版覆盖 6 家服务，12 条历史测速记录，2 条平台访问记录。** 采样日期从 2026 年 5 月 2 日到 12 月 6 日。收录公开评测中的单次读数和分组汇总，每行都保留来源。没有连续监测的服务暂不计算长期稳定性。

## 下载快，网页响应也快吗？

同一轮杏花云测试中，日本组下载最快，香港组的 HTTPS 请求延迟最低。美国组下载比香港组快，典型请求耗时却约为香港组的 2.7 倍。

| 地区 | 节点数 | 组内平均下载 | HTTPS 请求延迟中位数 |
|---|---:|---:|---:|
| 香港 | 5 | 21.07 MB/s | 415 ms |
| 日本 | 5 | 40.97 MB/s | 529 ms |
| 美国 | 5 | 28.74 MB/s | 1,131 ms |

2026-10-10 19:15，北京时间，广西移动 2 Gbps。原文只列出三组。完整测试的 21 条节点中有 20 条返回请求延迟，缺失值所属分组未披露。[来源与测试环境](https://sellvpn.net/posts/xinghuayun-review-2026/)

## 历史索引

| 服务 | 记录日期 | 可以查到什么 |
|---|---|---|
| [极速123](https://sellvpn.net/posts/jisu123-review-2026/) | 05-02 | 两条香港线路各发 5 个探测包，分别丢 2 个和 0 个 |
| [光年梯](https://sellvpn.net/posts/guangnianti-review-2026/) | 10-08、11-04 | 两次不同地区的客户端测速 |
| [杏花云](https://sellvpn.net/posts/xinghuayun-review-2026/) | 10-10 | 三个地区的下载均速和请求延迟 |
| [网际快车](https://sellvpn.net/posts/wangjikuai-review-2026/) | 11-04、12-06 | 家宽单次上下行读数，另有[平台访问测试](https://jichangceshi.com/posts/wangjikuaiche) |
| [山水云](https://sellvpn.net/posts/shanshuiyun-review-2026/) | 11-19、11-20 | 第三方单日和近 30 天可用率，统计口径不同 |
| [小明Cloud](https://sellvpn.net/posts/xiaomingcloud-review-2026/) | 12-03、12-05 | 两次随机抽测，其中一次触及探针上限 |

[首期分析 · 如何判断稳定性](reports/2026-12.md) · [下载空白采样表](templates/field-log.csv)

## 本地查询

下载发布版的 airport.sqlite，或在仓库根目录运行下面的命令。构建使用 Python 3.9 及以上版本，仅依赖标准库，无需联网。查询示例使用 SQLite 命令行。

```sh
python3 -m unittest -v
python3 build.py
sqlite3 -header -column airport.sqlite "SELECT date,provider,region,download_mbps,latency_type,latency_ms,loss_pct FROM history ORDER BY date,id;"
```

查找有明确观测窗口的可用率记录：

```sql
SELECT provider, date, environment, window, availability_pct, source
FROM history WHERE availability_pct IS NOT NULL;
```

## 来源和引用

本项目由 SellVPN 整理，首版以 SellVPN 文章为主要二手来源，部分记录转述用户截图及第三方平台。来源站可能包含商业推广。数据集没有统一复测所有线路，也不根据佣金或广告制作排名。

引用时请写明版本、记录 ID、日期及测试环境，并保留原始出处。例如“Airport Benchmark v0.1.0，记录 004–006，2026-10-10 广西移动，SpeedCentre+”。如发现数据错误，请通过 [Issues](https://github.com/wudaogang1/airport-benchmark/issues) 提供公开出处和需要更正的字段。

程序采用 [MIT 许可](LICENSE)。数据表整理与原创文档采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，限整理者享有权利的部分。原站文章、图片及商标归各自权利人所有。
