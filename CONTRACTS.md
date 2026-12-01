# 项目契约

[题集](EXERCISES.md) · [模型调用](MODEL_CALLS.md) · [公开样例](tests/samples.json)

签名只列调用接口。包级函数须能用 `from 包名 import 函数名` 调用。路径参数接受 `str | Path`。JSON 对象忽略键顺序，数组保留顺序，布尔值与整数分别比较。用 UTF-8，拒绝非有限 JSON 数值。随题 JSON 根对象的 `_comment` 是元数据，读取时忽略。题目未列出的根字段也可忽略。

<a name="cli"></a>
## CLI 和错误

成功退出码为 `0`，标准输出写一行结果 JSON，标准错误为空。下表中的失败均不写标准输出。错误行末尾有换行，表中 `N` 为从 1 计数的输入行号。错误结果的工具轨迹保留在程序内，工具错误仍可进入成功结果的 `trace`。

| 范围 | 触发条件 | 退出码 | 标准错误 | 是否继续 |
| --- | --- | --- | --- | --- |
| Q53–Q60 CLI | 参数缺失、类型不符、无效选项，包括 `k` 或步数不为正 | 2 | 参数诊断，文本不限 | 结束 |
| Q53 | 导入行字段缺失或清理后为空 | 1 | `INVALID_ROW N` | 整批回滚 |
| Q53–Q60 | 普通输入文件、数据库或回放编号不存在，所需数据库或资料 JSON 结构不符 | 1 | `INVALID_INPUT` | 结束 |
| Q54、Q58、Q60 | 工作文件或数据库写入失败 | 1 | `IO_ERROR` | 原已提交内容仍可读 |
| Q57、Q59、Q60 | 未知工具、参数错误、整数为负或主题找不到 | — | 空 | 记录 `UNKNOWN_TOOL`、`BAD_ARGS` 或 `NOT_FOUND`，继续取动作 |
| Q57–Q59 | 步数未尽但回放动作已读完 | 1 | `REPLAY_EXHAUSTED` | 结束 |
| Q57–Q60 | 最后一步结束时仍未返回最终动作 | 1 | `STEP_LIMIT` | 结束 |
| Q57–Q60 | 动作结构不符、多个工具调用、引用不匹配、证据不足、错误响应或未知传输错误 | 1 | `INVALID_RESPONSE` | 结束 |
| Q58 | 状态文件缺失、损坏、版本不支持或字段不一致 | 1 | `INVALID_STATE` | 结束 |
| Q59、Q60 | 缺少所选后端配置或端点不符 | 1 | `INVALID_CONFIG` | 结束 |
| Q52、Q59、Q60 | HTTP 401 或 403 | 1 | `AUTH_FAILED` | 结束 |
| Q52、Q59、Q60 | 超时或 HTTP 408 | 1 | `TIMEOUT` | 结束 |
| Q52、Q59、Q60 | 连接失败、HTTP 429 或 500–599 | 1 | `UNAVAILABLE` | 仅 429、503 可按网络规则重试 |

Q52 只返回对应字符串或 `None`。项目库的可预期失败用 `ValueError(错误行文本)` 传递给入口。命令参数错误由 CLI 判定。Q53 的数据库错误在读取旧库失败时用 `INVALID_INPUT`，在写入失败时用 `IO_ERROR`。Q58 已达到总步数上限时优先报 `STEP_LIMIT`。如果仍有步数且已无动作，优先报 `REPLAY_EXHAUSTED`，两种情况都不暂停。

<a name="storage"></a>
## 资料与检索接口

Q53 使用独立 SQLite 库。Q39 的两列表仍用于该单文件题。Q53 的表定义如下。

```sql
CREATE TABLE documents (
    id TEXT NOT NULL PRIMARY KEY,
    title TEXT NOT NULL,
    text TEXT NOT NULL
);
```

| 题号 | 包级接口 | 结果 |
| --- | --- | --- |
| Q53 | `catalog.import_file(db_path, source)` | 本批唯一编号数 `int` |
| Q53 | `catalog.find(db_path, query)` | `list[dict]`，每项含 `id`、`title` |
| Q54 | `catalog.export_snapshot(db_path, out)` | `{"exported": int, "changed": bool}` |
| Q55 | `local_rag.load_dataset(path)` | `{"documents": list, "evaluation": list}` |
| Q55 | `local_rag.search(documents, query, *, k, strategy="baseline")` | `list[dict]`，每项含 `id`、整数 `score` |
| Q55 | `local_rag.ask(documents, query, *, k, strategy="baseline")` | `{"answer": str \| None, "citations": list[str]}` |
| Q55 | `local_rag.evaluate(dataset, *, k, details=False)` | 三项指标，`details=True` 时附 `queries` |
| Q56 | `local_rag.compare_rankings(relevant, baseline, candidate, k)` | `improved`、`regressed` 和 `changes` |

资料项为 `{"id": str, "text": str}`。编号符合 Q18 的 ASCII 规则且唯一。评测项为 `{"query": str, "relevant_ids": list[str]}`，标注编号无重复且存在于资料中。Q53 仍接受任意非空白编号，Q54 导出供 Q55 使用时须检查编号符合 Q18，否则报 `INVALID_INPUT`。Q54 按编号排序并输出无 BOM 的紧凑 JSON，键声明顺序不影响实际文件，键按字母升序，末尾一个 LF。Q55 的 `baseline` 和 Q56 的 `candidate` 使用相同编号及排序规则。

<a name="agent"></a>
## Agent 与状态接口

- `tool_agent.load_case(path, case_id) -> dict` 返回 `{"question": str, "turns": list, "policies": dict[str, str]}`。允许在回放开始后按轮检查动作。
- `tool_agent.run(next_action, tools, *, max_steps) -> dict` 接收可调用对象 `next_action(previous)`，首轮传 `None`，其余轮传最后一项轨迹。动作结构沿用 Q45。工具映射的键是名称，值是 `handler(arguments) -> dict`。只有本题声明的工具可注册。工具返回 `{"value": 值}` 或 `{"error": "错误码"}`。
- `tool_agent.run_replay(case, *, max_steps, pause_after=None, state_path=None) -> dict` 和 `tool_agent.resume(state_path) -> dict` 供 Q57–Q58 使用。成功格式为 `{"status":"ok","answer":字符串,"trace":[...]}`。暂停也成功，`status` 为 `paused`，`answer` 为 `null`。
- `lookup_policy` 仅接受键 `topic`，值须是去掉空白后非空的字符串，按原字符串精确查表。未知主题为 `NOT_FOUND`。`sum_units` 仅接受键 `a`、`b`，值须是非负的 Python `int`，布尔值无效。不符合这些要求的已知工具调用返回 `BAD_ARGS`。
- Q27 的调用记录可用于本地调试。工具动作及网络消息使用 Q45 和本契约的数据结构。

Q58 起始步骤从 0 计数。每执行一个 `call` 或 `final` 增加 1。状态文件使用下列示例的全部字段，`version` 固定为整数 1，`steps` 和 `max_steps` 都是整数，布尔值无效。暂停态要求 `0 < steps < max_steps`、剩余动作非空、`result=null`，且轨迹项数等于 `steps`。终态 `status="done"`，`turns=[]`，`0 < steps <= max_steps`，轨迹项数等于 `steps - 1`，`result` 是完整的成功结果并含相同轨迹。状态写入和最终保存都用同目录临时文件，通过 `os.replace` 或 `Path.replace` 提交。恢复终态时直接返回 `result`。

```json
{"version":1,"status":"paused","steps":1,"max_steps":4,"policies":{"backup":"每日备份一次。"},"turns":[{"type":"call","name":"lookup_policy","arguments":{"topic":"backup"}},{"type":"final","text":"每日备份一次。"}],"trace":[{"tool":"calendar","result":{"error":"UNKNOWN_TOOL"}}],"result":null}
```

<a name="transport"></a>
## 网络与外接工具

1. 默认 `replay`。公开判分和 CI 注入模拟传输，使用虚拟密钥，无需启动 HTTP 服务。若自测 HTTP 传输，测试服务绑定 `127.0.0.1`、端口 `0`，结束后关闭。Ollama 只使用 `http://127.0.0.1:11434/api/chat`，本机预装模型。
2. Agent 工具是本地函数。Q57 和 Q59 只允许 `lookup_policy`、`sum_units`，Q60 只允许 `find_docs`。每轮至多一个工具调用。工具参数不能指定 URL、目录、端口或命令。请求只携带公开样例或学习者自己选择的资料片段。
3. `Transport.post(url, *, headers, body, timeout) -> dict`。输入是完整 URL 字符串、字符串到字符串的请求头、可序列化的 JSON 对象、正的超时秒数。返回 `{"status": int, "headers": dict[str, str], "body": str}`，响应正文已用 UTF-8 解码。HTTP 错误同样返回这三个键。连接失败抛出 `ConnectionError`，超时抛出 `TimeoutError`，编码错误或其他传输异常按 `INVALID_RESPONSE` 处理。请求头只用 `Content-Type: application/json` 和当前云端的 `Authorization: Bearer …`。
4. 每个模型轮次最多 3 次物理请求，默认总预算为 30 秒。每次把剩余秒数传给传输层。只有 HTTP 429、503 可按 Q49 使用响应头 `Retry-After`（头名忽略大小写）或退避。通过注入 `now()`（单调秒数）和 `wait(seconds)` 测试，无真实睡眠。重试次数不计入 Agent 步数。未能获得后续请求机会时保留最近的 HTTP 错误。
5. Q59 的并发入口使用 Q50/Q51 的并发上限和逐项超时。每项从真正启动时计时，取消传播给进行中的操作。连接日志可记录状态码和耗时，密钥不写入输出、状态或样例。

真实远端仅允许 DeepSeek 的固定地址和百炼华北 2（北京）的工作空间地址，不跟随重定向。百炼基地址使用 HTTPS，主机名形如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，工作空间编号须为非空的 ASCII 字母、数字或连字符组合。路径为 `/compatible-mode/v1`，末尾可有一个斜杠。拒绝额外端口、用户信息、查询参数、片段和其他地域。第一条需要模型的请求前校验配置，非法地址返回 `INVALID_CONFIG`，传输调用次数为 0。发生网络错误时保留所选后端，按本节的重试和错误规则处理。

| Q59 包级接口 | 结果 |
| --- | --- |
| `assistant_cli.ask(documents, query, *, k, backend="replay", transport=None, env=None, now=None, wait=None)` | 问答 JSON 对象 |
| `assistant_cli.agent(case, *, max_steps, backend="replay", transport=None, env=None, now=None, wait=None)` | Q57 的结果 |
| `assistant_cli.ask_many(queries, ask_one, *, limit, timeout, timeout_scope=None)` | 可等待，按 Q51 返回列表 |
| `assistant_cli.run_agent(question, tools, *, max_steps, backend, transport=None, env=None, now=None, wait=None)` | Q57 的结果。Q60 可传本地 `find_docs` 工具。该入口用于真实后端 |
| `assistant_suite.run(input_path, workdir, query, *, k, strategy="baseline", backend="replay", transport=None, env=None, now=None, wait=None)` | Q60 的结果。将注入参数传给 Q59 |

`env` 缺省时读环境变量。`now` 和 `wait` 缺省时分别使用单调时钟及同步等待。显式提供任一参数时使用传入对象。Q51 和 `ask_many` 的 `timeout_scope` 接收秒数并返回异步上下文管理器，缺省用 `asyncio.timeout`。其测试替身可立即抛出 `TimeoutError`。

<a name="evidence"></a>
## 请求与证据

- Q59 `replay` 的问答沿用 Q55。`ollama`、`deepseek`、`qwen` 先用 Q55 排序。对前 `k` 篇资料用 Q16 切片，`size=160`、`overlap=24`。每篇取匹配分最高的正分片段，同分取起点最小者。用 Q17 按资料排名装入 360 字符预算，长度只计片段原文。通过 Q44 的检索接口组装为 `"[编号] 原文"` 列表。
- 送给问答模型的历史有两条消息。首条 `system` 文字为「只回答给定证据中的一条完整片段，并在末尾附一个引用。返回 answer 和 citations 两个 JSON 字段。」第二条 `user` 的正文为序列化后的 `{"question": 查询, "evidence": ["[编号] 原文", ...]}`。空证据返回 `{"answer":null,"citations":[]}`，不调用传输。
- 用 Q18/Q19 检查模型回答。答复只含 `answer` 和 `citations`。后者恰含一个已提供的编号 `id`。前者须等于该片段原文、一个空格、`[doc:id]` 的连接值。保留引用后缀。Q60 用同一规则验收真实后端。回放只返回原文和编号。
- Agent 首轮历史是 `system`「使用提供的工具获取答案，每轮最多调用一个。」和 `user` 问题。每轮的 `tools` 中每项用 `{"type":"function","function":{...}}` 封装。参数类型为对象，`required` 列全参数，`additionalProperties=false`。Q57 的工具顺序为 `lookup_policy`、`sum_units`，描述依次为「查询主题」「相加单位」，参数依次为字符串 `topic`、整数 `a` 和 `b`。Q60 的工具描述为「检索资料」，参数为字符串 `query`。工具结果以 JSON 字符串发送。字符串内的 JSON 比较忽略空白及键顺序。
- Ollama 的参数对象放在 `message.tool_calls[0].function.arguments`，结果行带 `tool_name`。云端从 `choices[0].message` 取正文或工具调用，`arguments` 是 JSON 字符串，结果行带原 `tool_call_id`。历史保留上一轮的助手消息，紧接工具结果，再请求同一后端。
- Q60 真实后端的 `user` 文本为 JSON，含原 `question`、按所选策略组装的 `evidence` 和 `instruction`。该指令固定为「先用原问题调用 find_docs，再返回只含 answer 和 citations 的 JSON。answer 使用一条完整证据并附引用。」第二轮用同一个会话回传 `find_docs` 结果。

<a name="typecheck"></a>
## 类型验收

Q44、Q45 使用 `python -m mypy --strict --python-version 3.11 q44.py q45.py`。Q44 检索方法的 `limit` 为具名参数。`search` 返回 `Iterable[tuple[str,str]]`。Q45 的两类返回对象以 `type` 的字面值区分，分支中可读各自字段。类型检查属于这两题的验收，其余离线题可用标准库运行。
