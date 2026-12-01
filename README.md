# AI-Noob · 面向 Agent 和 RAG 的 Python 练习

60 道中文题，从标准输入、函数和文件操作练到 RAG、工具调用与模型适配。前四阶段覆盖入门到进阶，第五阶段的 8 道题是多模块实战。

[题集](EXERCISES.md) · [项目契约](CONTRACTS.md) · [模型调用指南](MODEL_CALLS.md) · [公开样例](tests/samples.json)

## 学习路线

| 阶段 | 题号 | 练习重点 |
| --- | --- | --- |
| [单文件入门](EXERCISES.md#stage-1) | Q01–Q12 | 控制流、数字、字符串、容器、逐行输入 |
| [单文件进阶](EXERCISES.md#stage-2) | Q13–Q28 | 函数接口、数据转换、分词排序、引用、配置和回归测试 |
| [本地数据处理](EXERCISES.md#stage-3) | Q29–Q39 | JSON、CSV、UTF-8、时间、快照和 SQLite |
| [可组合的程序部件](EXERCISES.md#stage-4) | Q40–Q52 | 生成器、对象、类型、资源恢复、异步、取消、重试 |
| [项目实战](EXERCISES.md#stage-5) | Q53–Q60 | 包与 CLI、检索评估、回放恢复、HTTP 模型、联合流程 |

- **检索主线**按 Q13–Q19 和 Q44 准备处理函数，再做 Q53 入库、Q54 导出、Q55 检索问答、Q56 策略对比。Q59 接入片段预算和证据校验，Q60 复用两种检索策略。
- **Agent 主线**从 Q45 动作格式进入 Q57 工具循环。Q48–Q52 提供 Q59 的重试、并发、超时和错误映射，Q60 用 Q59 驱动检索工具。
- **独立练习**可单做 Q22–Q24、Q27、Q30–Q36、Q38、Q40–Q43、Q46–Q47。Q28 验收 Q13/Q14。Q58 延伸 Q57，练习本地恢复，单独验收。

## 运行与判分

需要 Python 3.11 或更高版本。Q01–Q52 的单文件按 `q01.py` 这样的规则命名，Q28 的测试放在 `test_search.py`。Q53–Q60 使用各题约定的包名。可以把代码放在任一独立目录，再用 `--root` 指定。

```text
python -X utf8 tools/grade.py Q01 --root .
python -X utf8 tools/grade.py Q59 --root .
```

样例为公开输入、期望输出和调用驱动。每组在独立临时目录运行，检查结果、退出码和相关文件。CLI 参数错误、接口签名和 JSON 格式见契约。判分默认每步最多 10 秒，可用 `--timeout` 调整。Q44/Q45 的静态验收命令见 [类型契约](CONTRACTS.md#typecheck)。

CI 在 Linux 和 Windows 检查所有公开用例的定义并运行判分器测试。学习者实现的行为由上面的判分命令检验。模型测试注入模拟传输，不需要密钥、Ollama 或外部服务。

本地可以复现 CI 的全部检查，无需访问 GitHub 或安装依赖。

```text
python -X utf8 tools/grade.py --check
python -X utf8 -m unittest discover -s tests
```

单独做 Q44/Q45 的静态验收时，若尚未安装 mypy，可临时使用清华 TUNA 镜像。已有本地 wheel 时也可离线安装。[清华 TUNA 使用说明](https://mirrors.tuna.tsinghua.edu.cn/help/pypi/)

```text
python -m pip --isolated --disable-pip-version-check install -i https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple mypy
```

若 `build/wheels` 有适用的 mypy 和依赖 wheel，可用 `python -m pip --disable-pip-version-check install --no-index --find-links build/wheels mypy`。

真实模型联调由学习者主动开启。千问固定使用百炼华北 2（北京），本地 Ollama 可复用已有模型或从魔搭获取权重后离线导入。[模型调用指南](MODEL_CALLS.md)

## 随题数据与使用权

文件已随仓库提供，可按题目直接读取。JSON 根对象的 `_comment` 为说明字段。

| 文件 | 用途 | 许可 |
| --- | --- | --- |
| [Q31_palmer_penguins.csv](datasets/Q31_palmer_penguins.csv) | 科研观测数据，供 CSV 分组汇总 | CC0 1.0 Universal |
| [Q53_catalog.txt](datasets/Q53_catalog.txt) | 资料导入和查询 | The Unlicense |
| [Q55_rag.json](datasets/Q55_rag.json) | 检索评测和难负例 | The Unlicense |
| [Q57_agent.json](datasets/Q57_agent.json) | 工具回放和暂停恢复 | The Unlicense |
| [Q59_backends.json](datasets/Q59_backends.json) | Ollama、DeepSeek、通义千问的模拟请求与响应 | The Unlicense |
| [Q60_workflow.txt](datasets/Q60_workflow.txt) | 联合实战语料 | The Unlicense |

Palmer Penguins 可复制、改编、再分发和商用，无许可署名要求。科研写作可引用作者论文。[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) · [数据出处](https://raw.githubusercontent.com/cran/palmerpenguins/0.1.1/inst/extdata/penguins.csv) · [作者论文](https://journal.r-project.org/articles/RJ-2022-020/)

原创题目、样例和判分工具采用 **The Unlicense**，可复制、改编、再分发和商用。GitHub 许可证选择 **The Unlicense**，或直接保留根目录许可文件。[LICENSE](LICENSE)
