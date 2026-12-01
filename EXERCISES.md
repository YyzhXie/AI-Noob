# Python 编程练习题

[学习路线与使用说明](README.md) · [模型调用指南](MODEL_CALLS.md) · [项目契约](CONTRACTS.md) · [公开样例](tests/samples.json)

| 阶段 | 题号 | 阶段产出 |
| --- | --- | --- |
| [一、单文件入门](#stage-1) | Q01–Q12 | 解析请求、计算额度和整理输入 |
| [二、单文件进阶](#stage-2) | Q13–Q28 | 写出能组合的分词、候选、引用和配置函数 |
| [三、本地数据处理](#stage-3) | Q29–Q39 | 读取记录和文件，保存快照和批次结果 |
| [四、可组合的程序部件](#stage-4) | Q40–Q52 | 为检索和工具调用准备可替换、可等待的部件 |
| [五、项目实战](#stage-5) | Q53–Q60 | 从资料目录走到可切换后端的 Agent 问答 |

运行环境为 Python 3.11 或更高版本。离线运行使用标准库。Q44、Q45 的静态验收另用 mypy。命令样例默认从仓库根目录运行，`build/` 由练习程序按需创建。函数题的「输入」展示调用方式，「输出」展示返回值、异常或状态变化。多条命令的输出按输入顺序列出。JSON 样例按解析后的值比较，数组保留规定的顺序。机器可读结果输出到标准输出，诊断信息输出到标准错误。

<a name="stage-1"></a>
## 一、单文件入门

<a name="q01"></a>
### Q01 · 估算批量请求费用

一批请求共使用 `n` 个计费单位。每开始一组 `unit` 个单位，就按 `price` 分收费。输入一行三个以空格分隔的整数，依次为 `n unit price`，其中 `n ≥ 0`、`unit > 0`、`price ≥ 0`。输出计费组数和总费用（分），用一个空格隔开。零用量计为零组。输入值最多为 `10¹⁸`，费用需精确。

**输入**

```text
2001 1000 7
```

**输出**

```text
3 21
```

<a name="q02"></a>
### Q02 · 格式化排队等待时间

输入一个非负整数，表示等待的毫秒数。输出 `小时:分钟:秒.毫秒`。小时可超过 23，且不用补零。其余部分分别补足两位、两位和三位。

**输入**

```text
3661005
```

**输出**

```text
1:01:01.005
```

<a name="q03"></a>
### Q03 · 判定请求能否进入队列

输入一行四个整数，依次表示请求大小、系统上限、排队人数、是否暂停。前三项均为非负数，暂停标记只能是 `0` 或 `1`。按顺序检查以下规则，输出第一条符合的结果。

1. 系统暂停时输出 `PAUSED`。
2. 请求大小大于上限时输出 `TOO_LARGE`。
3. 排队人数 ≥ 10 时输出 `BUSY`。
4. 其余情况输出 `ACCEPTED`。

**输入**

```text
100 100 10 0
```

**输出**

```text
BUSY
```

<a name="q04"></a>
### Q04 · 计算给下一次请求留下多少额度

输入一行两个整数，分别为总额度和为回答预留的额度。再输入一行由空格分隔的历史消息长度，允许空行。所有值都为非负整数，每条消息花费其长度对应的额度。输出 `余额 超额`，分别是扣除预留和历史长度后还可用的额度与超出的额度，两者都不得为负。

**输入**

```text
20 8
4 9 0
```

**输出**

```text
0 1
```

<a name="q05"></a>
### Q05 · 规范化资料标签

输入一行用英文逗号隔开的标签，每段只包含英文字母、数字、空白或连字符。去掉每段首尾空白，将英文字母转成小写，丢弃空标签。按原顺序以 `|` 连接，保留重复标签。全部为空时输出 `EMPTY`。

**输入**

```text
 Python , ,RAG,tool-use, python
```

**输出**

```text
python|rag|tool-use|python
```

<a name="q06"></a>
### Q06 · 解析一条聊天命令

输入一行文本。去掉首尾空白后，取第一个由空白分隔的词作为命令，剩余文字去掉首尾空白后作为参数，保留参数内部的空白。匹配命令时忽略英文字母大小写。

- `/help` 无参数时输出 `HELP`。
- `/find` 有参数时输出 `SEARCH`、一个空格和参数。缺少参数时输出 `MISSING_QUERY`。
- 空白行、未知命令及带参数的 `/help` 均输出 `INVALID`。

**输入**

```text
  /FiNd   python  typing
```

**输出**

```text
SEARCH python  typing
```

<a name="q07"></a>
### Q07 · 生成资料预览

第一行输入非负整数 `limit`，第二行输入原文。原文包含的空格应保留。若字符数不超过 `limit`，输出完整原文。需要缩短且 `limit > 0` 时，末尾用一个字符 `…` 表示省略，输出总长度恰好为 `limit`。当 `limit=0` 时输出空行。字符按 Python 字符串的下标计数。

**输入**

```text
5
建立检索索引
```

**输出**

```text
建立检索…
```

<a name="q08"></a>
### Q08 · 找出首次连续失败

第一行输入两个整数 `n m`，其中 `n ≥ 0`、`m ≥ 1`。接下来 `n` 行按时间顺序给出 `OK` 或 `FAIL`。找出首次连续达到 `m` 次失败时，这组连续失败的起始位置。位置从 1 开始，找不到时输出 `0`。

**输入**

```text
7 3
FAIL
FAIL
OK
FAIL
FAIL
FAIL
FAIL
```

**输出**

```text
4
```

<a name="q09"></a>
### Q09 · 统计一轮任务的状态

从标准输入读取到文件结束，每行一项。去掉行首尾空白，以不区分英文字母大小写的方式识别 `ok`、`retry` 和 `fail`。忽略空白行，其他内容归为 `invalid`。按上述四种状态的顺序各输出一行，内容为状态名、一个空格和数量。没有记录的状态也输出 0。

**输入**

```text
 OK
retry

timeout
FAIL
```

**输出**

```text
ok 1
retry 1
fail 1
invalid 1
```

<a name="q10"></a>
### Q10 · 合并两轮资料编号

输入两行，每行是以空白分隔的资料编号，允许空行。先处理第一轮，再处理第二轮，编号按首次出现的顺序输出，每个编号只出现一次。编号区分大小写，输出以单个空格分隔。两轮都没有编号时输出 `EMPTY`。

**输入**

```text
d9 d2 d9 D2
d2 d3 d1
```

**输出**

```text
d9 d2 D2 d3 d1
```

<a name="q11"></a>
### Q11 · 统计规范化后的标签

沿用 Q05 的规则处理一行标签。输出每个有效标签和它出现的次数，中间用一个空格隔开。按次数降序排列，同次数按标签升序排列。没有有效标签时输出 `EMPTY`。

**输入**

```text
 RAG , tool,python,rag, , PYTHON
```

**输出**

```text
python 2
rag 2
tool 1
```

<a name="q12"></a>
### Q12 · 汇总资料片段的长度

输入一行以空白分隔的非负整数，表示各片段的长度。依次输出片段数、总长度、最短长度、最长长度和平均长度的整数部分，以单个空格分隔。长度为 0 的片段也计数。空行输出 `0 0 - - -`。

**输入**

```text
0 6 3 4
```

**输出**

```text
4 13 0 6 3
```

**输入（边界样例）**

一个空行。

**输出**

```text
0 0 - - -
```

---

<a name="stage-2"></a>
## 二、单文件进阶

<a name="q13"></a>
### Q13 · 拆出可检索的词

实现 `search_terms(text)`。每段连续的 ASCII 英文字母或数字算一个词，先按原文顺序取出各词，再把其中的英文字母转为小写。保留重复词。下划线、非 ASCII 字符和标点都用于分隔。

**输入**

```python
search_terms("RAG_v2，Doc-42 + RAG Café")
```

**输出**

```python
["rag", "v2", "doc", "42", "rag", "caf"]
```

<a name="q14"></a>
### Q14 · 为候选资料计算匹配分

实现 `score_overlap(query, text)`。调用 Q13 的分词函数，每个同时出现在查询和资料中的不同词贡献 1 分。重复出现的词只计一次，返回整数得分。

**输入**

```python
score_overlap("RAG rag v2", "V2 retrieval for RAG")
```

**输出**

```python
2
```

<a name="q15"></a>
### Q15 · 整理检索候选

可用 Q14 计算各资料分数，再用本题统一候选结果。

实现 `top_sources(hits, k)`。`hits` 是 `(来源编号, 分数)` 二元组组成的列表，分数为整数，可为负。一个来源可能出现多次，保留其最高分。先按分数从高到低排列，同分按区分大小写的来源编号升序排列，返回前 `k` 项的新列表。若 `k ≤ 0`，返回空列表。调用前后原列表相同。

**输入**

```python
top_sources([("b", 4), ("a", 4), ("b", 2), ("c", 7), ("d", -1)], 3)
```

**输出**

```python
[("c", 7), ("a", 4), ("b", 4)]
```

<a name="q16"></a>
### Q16 · 保留片段在原文中的位置

Q07 只生成预览，本题保留原文中的完整位置，供后续记录引用。

实现 `chunk_text(text, size, overlap)`。从位置 0 开始，每段最多取 `size` 个字符。下一段的起点比当前起点增加 `size - overlap`。一旦当前段到达原文末尾，结束切分。返回由 `(起点, 终点, 片段)` 组成的列表，终点为右开下标。位置按 Python 字符串下标计。参数必须满足 `size > 0` 且 `0 ≤ overlap < size`，否则抛出 `ValueError`。合法参数下的空字符串返回空列表。

**输入**

```python
chunk_text("检索很实用", 3, 1)
```

**输出**

```python
[(0, 3, "检索很"), (2, 5, "很实用")]
```

<a name="q17"></a>
### Q17 · 为上下文挑选资料

可用 Q16 的片段长度作为候选长度，并用 Q04 的余额作为本题预算。

实现 `pack_context(candidates, budget)`。`candidates` 是按优先级排列的 `(编号, 长度)` 列表，编号唯一，长度和预算都是非负整数。按顺序考虑每个候选，能放入剩余预算就选中。超出时跳过该项，继续检查后面的候选。返回 `(选中编号列表, 剩余预算)`，零长度候选也可以入选。

**输入**

```python
pack_context([("a", 4), ("b", 5), ("c", 2), ("d", 0)], 6)
```

**输出**

```python
(["a", "c", "d"], 0)
```

<a name="q18"></a>
### Q18 · 从回答中提取引用

实现 `extract_citations(text)`，识别完整的 `[doc:编号]` 标记。编号匹配 ASCII 范围 `[A-Za-z][A-Za-z0-9_-]*`。标记和编号均区分大小写，内部不允许有空白。按首次出现的顺序返回编号，每个编号只出现一次。相邻的合法标记都要识别。

**输入**

```python
extract_citations("依据 [doc:A_1][doc:b-2]、[doc:9x]、[DOC:Z]、[doc: A]、[doc:A_1]。")
```

**输出**

```python
["A_1", "b-2"]
```

<a name="q19"></a>
### Q19 · 区分可用引用和无效引用

实现 `review_citations(text, allowed_ids)`。用 Q18 提取引用。把引用按首现顺序放入 `valid` 或 `unknown`，依据是编号是否出现在 `allowed_ids`。返回两个列表组成的字典。允许编号列表为空或含重复项，输入保持原样。

**输入**

```python
review_citations("[doc:b] [doc:x] [doc:a] [doc:x]", ["a", "b", "a"])
```

**输出**

```python
{"valid": ["b", "a"], "unknown": ["x"]}
```

<a name="q20"></a>
### Q20 · 查找包含多个标签的资料

沿用 Q05 的标签清理规则。这里查询的是同时具备多项标签的资料。

实现 `find_by_tags(docs, query)`。`docs` 是从资料编号到标签列表的字典，`query` 是标签列表。先去掉标签首尾空白并统一英文字母大小写，再忽略空标签和重复标签。返回包含全部有效查询标签的资料编号，按编号升序排列。只要有一个查询标签从未出现，结果为空。查询没有有效标签时也返回空列表。

**输入**

```python
find_by_tags(
    {"b": ["rag", "Python"], "a": ["rag"], "c": [" RAG ", "python", "rag"]},
    [" RAG ", "PYTHON", "python", " "],
)
```

**输出**

```python
["b", "c"]
```

<a name="q21"></a>
### Q21 · 建立词到资料的清单

实现 `build_postings(documents)`。`documents` 是从资料编号到正文的字典。用 Q13 提取每篇正文中的词，返回从词到包含该词的资料编号列表的字典。每个列表按编号升序，编号不重复。空正文不会生成词。结果中的键也按词的升序迭代，方便输出到文件。

**输入**

```python
build_postings({"b": "RAG rag v2", "a": "search rag", "c": ""})
```

**输出**

```python
{"rag": ["a", "b"], "search": ["a"], "v2": ["b"]}
```

<a name="q22"></a>
### Q22 · 对账批量任务结果

实现 `reconcile(request_ids, results)`。`request_ids` 是按提交顺序排列的唯一字符串列表，`results` 是乱序收到的 `(请求编号, 结果值)` 列表。

- `received` 按提交顺序记录已收到的 `(请求编号, 结果值)`。同一已知编号收到多次时保留第一条，即使其值是 `None`。
- `missing` 按提交顺序记录没有返回的编号。
- `unexpected` 按首次出现的顺序记录未提交过的编号，同一编号只记录一次。

**输入**

```python
reconcile(["b", "a", "c"], [("a", None), ("x", 0), ("a", 5), ("b", 3), ("x", 7)])
```

**输出**

```python
{"received": [("b", 3), ("a", None)], "missing": ["c"], "unexpected": ["x"]}
```

<a name="q23"></a>
### Q23 · 将资料编号与正文配对

实现 `join_documents(ids, texts)`。两份输入依次交付编号和正文，可以只读取一遍。编号是非空字符串且必须唯一，正文允许是空字符串。按输入顺序返回 `{"id": 编号, "text": 正文}` 组成的列表。如果输入长度不同或编号重复，抛出 `ValueError`。

**输入**

```python
join_documents(iter(["d2", "d1"]), iter(["索引", ""]))
join_documents(iter(["d2", "d1"]), iter(["索引"]))
```

**输出**

第一次返回 `[{"id": "d2", "text": "索引"}, {"id": "d1", "text": ""}]`。第二次抛出 `ValueError`。

<a name="q24"></a>
### Q24 · 让各会话保有独立的消息列表

实现 `append_message(text, history=None)`。如果提供消息列表 `history`，返回保留原有顺序并在末尾增加 `text` 的新列表。没有历史时开启一个新列表。原列表保持原样。消息都是字符串，函数的多次调用互不影响。

**输入**

```python
original = ["first"]
one = append_message("second", original)
original, one, append_message("new"), append_message("again")
```

**输出**

```python
(["first"], ["first", "second"], ["new"], ["again"])
```

<a name="q25"></a>
### Q25 · 合并两层运行配置

实现 `resolve_config(defaults, overrides)`，返回一份独立的运行配置。两份输入均为 JSON 可表示的字典。键只在一侧出现时保留该侧的值。同一键在两侧的值都是对象时，按同样规则合并其内部字段。其他情况用后者替换前者，空列表、`False`、`0` 和 `None` 均可作为覆盖值。改动输出中的任何可变对象时，两份输入都应保持原样。

**输入**

```python
resolve_config(
    {"search": {"k": 4, "enabled": True}, "tags": ["demo"], "workers": 2},
    {"search": {"k": 0, "enabled": False}, "tags": [], "workers": None},
)
```

**输出**

```python
{"search": {"k": 0, "enabled": False}, "tags": [], "workers": None}
```

<a name="q26"></a>
### Q26 · 检查合并后的运行配置

实现 `check_settings(config)`。配置是 Q25 返回的字典。依次检查 `backend`、`k` 和 `trace`。字段缺失、值不符合要求时，把字段名加入列表并返回。允许额外字段。`backend` 必须是 `replay`、`ollama`、`deepseek` 或 `qwen`，`k` 必须是 1 至 20 的整数，布尔值无效，`trace` 必须是布尔值。

**输入**

```python
check_settings({"k": True, "backend": "cloud", "trace": False})
check_settings({"backend": "replay", "k": 20})
```

**输出**

```python
["backend", "k"]
["trace"]
```

<a name="q27"></a>
### Q27 · 组装工具调用记录

实现 `prepare_call`。第一个位置参数是工具名称，后续任意数量的位置参数依次进入 `items`。调用者可以通过 `timeout` 指定超时秒数，默认是 `5`。其余具名参数全部进入 `labels`，其中允许存在名为 `tool` 的标签。返回包含 `tool`、`items`、`timeout`、`labels` 的字典。没有名称的调用应抛出 `TypeError`。每次调用都生成独立的 `items` 列表和 `labels` 字典。

**输入**

```python
prepare_call("search", "rag", "cache", timeout=2, tool="alias", trace_id="r7")
prepare_call("ping")
```

**输出**

```python
{"tool": "search", "items": ["rag", "cache"], "timeout": 2,
 "labels": {"tool": "alias", "trace_id": "r7"}}
{"tool": "ping", "items": [], "timeout": 5, "labels": {}}
```

<a name="q28"></a>
### Q28 · 用一组输入复现检索回归

为 Q13 和 Q14 编写可运行的自动测试。分别覆盖空字符串、重复词、非 ASCII 分隔、大小写、查询与正文颠倒时分数一致，以及无共有词。每个案例可单独辨认。故意替换为一份忽略大小写规范的分词实现时，应有案例失败。下例用案例名和结果列表说明预期，测试工具的实际报告可采用自身格式。

将测试放在 `test_search.py`，用 `unittest` 发现并运行。从 `q13` 和 `q14` 导入被测函数。六类输入均见 [公开样例](tests/samples.json) 中的 Q13、Q14 和 Q28。

**输入**

```python
# 两个案例分别将原文和预期结果交给 search_terms 的测试。
cases = [("empty", "", []), ("mixed_case", "Rag RAG", ["rag", "rag"])]
```

**输出**

```text
实现正确时      empty 通过，mixed_case 通过
遗漏小写处理时  empty 通过，mixed_case 失败
```

---

<a name="stage-3"></a>
## 三、本地数据处理

<a name="q29"></a>
### Q29 · 修整逐行接收的事件

Q09 统计文本状态，本题先把事件整理成能进一步汇总的记录。

实现 `normalize_events(lines)`。`lines` 是逐行交付字符串的输入，可以只读取一遍。空白行忽略。非空行必须是一个 JSON 对象，包含非空字符串 `id` 和非负整数 `tokens`。清理 `id` 的首尾空白后再判断是否为空。`true`、`false` 和 `2.0` 都不是有效的 `tokens`。可忽略额外字段。返回 `(事件列表, 错误列表)`，两者内部都保留输入顺序。

- 有效事件只保留清理后的 `id` 和 `tokens`。
- JSON 无法解析时记录 `(行号, "INVALID_JSON")`。JSON 中的 `NaN`、`Infinity` 和 `-Infinity` 也属于无效 JSON。
- JSON 可解析但数据不合规时记录 `(行号, "INVALID_EVENT")`。
- 行号从 1 开始计算，空白行也占行号。

**输入**

```python
normalize_events(iter([
    '{"id":" a ","tokens":0}',
    "",
    '{"id":"b","tokens":true}',
    '{bad}',
    '{"id":"c","tokens":3,"source":"demo"}',
]))
```

**输出**

```python
([{"id": "a", "tokens": 0}, {"id": "c", "tokens": 3}],
 [(3, "INVALID_EVENT"), (4, "INVALID_JSON")])
```

<a name="q30"></a>
### Q30 · 还原跨传输块切开的文字

实现 `decode_transport(chunks)`。输入是按顺序收到的字节块，可能只能迭代一遍。各块拼在一起表示一段 UTF-8 文字。同一个字符的字节可能来自不同块，空块需要容忍。边读取边解码，返回还原后的字符串，无需先保留一份完整的原始字节。无法还原或最后一个字符未收全时抛出 `UnicodeDecodeError`。

**输入**

```python
decode_transport(iter([b"RAG ", b"\xe6\xa3", b"", b"\x80\xe7\xb4\xa2"]))
decode_transport([b"\xe6\xa3"])
```

**输出**

第一次返回 `"RAG 检索"`，第二次抛出 `UnicodeDecodeError`。

<a name="q31"></a>
### Q31 · 汇总企鹅观测中的体重

用单文件脚本 `q31.py` 读取 [Q31 Palmer Penguins 数据](datasets/Q31_palmer_penguins.csv)。脚本接受两个位置参数，依次为 CSV 路径和年份。文件开头以 `#` 标记的连续注释行之后是 CSV 表头。用 `year` 筛选观测，再用 `species` 分组。

每组统计全部观测数、`body_mass_g` 有值的观测数、有效体重的算术平均值。体重字段的 `NA` 表示缺失，仍计入全部观测数。其他字段缺失时，仍按该行体重是否有效决定是否纳入平均。平均值以克为单位，四舍五入保留两位小数。某组没有有效体重时输出 `NA`。按物种名升序输出 CSV，查询年份没有观测时只输出表头。

**输入**

```text
python q31.py datasets/Q31_palmer_penguins.csv 2007
```

**输出**

```csv
species,records,measured,mean_mass_g
Adelie,50,49,3696.43
Chinstrap,26,26,3694.23
Gentoo,34,34,5070.59
```

改用 `2008` 时，Adelie 行是 `Adelie,50,50,3742.00`，Chinstrap 行是 `Chinstrap,18,18,3800.00`。用 `2009` 时 Gentoo 行是 `Gentoo,44,43,5140.70`。不存在的年份只输出表头。若组内唯一一条记录的体重为 `NA`，对应行如 `Adelie,1,0,NA`。全部分组的预期输出见 [公开样例](tests/samples.json) 的 Q31。

<a name="q32"></a>
### Q32 · 给逐行导入生成摘要

实现 `summarize_events(events, issues)`，接收 Q29 的两类结果。按每个编号汇总记录数 `count` 和消耗量 `tokens`。同时按错误码统计出现次数，不把错误行计入消耗。返回含 `by_id` 和 `errors` 的字典，前者为按编号升序排列的列表，后者为按错误码升序迭代的字典。

**输入**

```python
summarize_events(
    [{"id": "b", "tokens": 0}, {"id": "a", "tokens": 2}, {"id": "a", "tokens": 3}],
    [(4, "INVALID_JSON"), (5, "INVALID_EVENT"), (7, "INVALID_JSON")],
)
```

**输出**

```python
{
    "by_id": [{"id": "a", "count": 2, "tokens": 5}, {"id": "b", "count": 1, "tokens": 0}],
    "errors": {"INVALID_EVENT": 1, "INVALID_JSON": 2},
}
```

<a name="q33"></a>
### Q33 · 生成资料目录清单

实现 `list_documents(root)`。`root` 是一个目录路径。递归找到名称以小写 `.txt` 结尾的普通文件，返回 `(相对路径, 文件字节数)` 列表。相对路径统一使用 `/`，按完整相对路径升序排列。忽略符号链接文件和符号链接目录。根路径不存在、不是目录或本身是符号链接时抛出 `ValueError`。只需本地生成如下输入文件并测试，空目录也是合法输入。没有创建符号链接权限时，只跳过符号链接的专项测试。

**输入**

```text
list_documents("notes")

notes/intro.txt       8 字节
notes/notes.md       16 字节
notes/zh/guide.txt    9 字节
notes/zh/guide.TXT    9 字节
notes/empty.txt       0 字节
```

**输出**

```python
[("empty.txt", 0), ("intro.txt", 8), ("zh/guide.txt", 9)]
```

<a name="q34"></a>
### Q34 · 比较两份资料目录清单

实现 `diff_manifests(before, after)`，接收 Q33 在两个时点生成的清单。返回含 `added`、`removed` 和 `size_changed` 的字典。前两项分别是新增和删除的路径列表，第三项由 `(路径, 旧字节数, 新字节数)` 组成，仅包含两次都出现且大小不同的文件。三个列表均按路径升序排列。

**输入**

```python
diff_manifests(
    [("docs/a.txt", 5), ("docs/b.txt", 2), ("keep.txt", 1)],
    [("docs/b.txt", 0), ("docs/c.txt", 4), ("keep.txt", 1)],
)
```

**输出**

```python
{"added": ["docs/c.txt"], "removed": ["docs/a.txt"], "size_changed": [("docs/b.txt", 2, 0)]}
```

<a name="q35"></a>
### Q35 · 按同一时钟归档请求

实现 `count_by_utc_day(timestamps)`。输入是日期时间字符串列表，每条为 `YYYY-MM-DDTHH:MM:SSZ` 或 `YYYY-MM-DDTHH:MM:SS±HH:MM`。使用实际存在的日期和时间，时区偏移的小时在 `0–23`、分钟在 `0–59`。转换为 UTC 后，按 UTC 日期计数，返回按日期升序排列的 `(YYYY-MM-DD, 数量)` 列表。允许多条记录表示同一时刻。任一字符串的格式、日期或时间非法，或转换后的年份超出 `0001–9999` 时，抛出 `ValueError`。

**输入**

```python
count_by_utc_day([
    "2025-03-02T01:00:00+08:00",
    "2025-03-01T17:00:00Z",
    "2025-03-01T23:30:00-02:00",
])
```

**输出**

```python
[("2025-03-01", 2), ("2025-03-02", 1)]
```

<a name="q36"></a>
### Q36 · 从配置文本启动检索任务

实现 `load_runner_settings(text, overrides)`。从 TOML 文本的 `[runner]` 读取设置。项目默认值为 `{"backend": "replay", "k": 3, "trace": False}`，配置文本覆盖默认值，`overrides` 再覆盖配置文本。沿用 Q25 的合并规则和 Q26 的字段检查。允许文本为空和缺少 `[runner]`，表中的值及覆盖项均为 JSON 可表示的数据。配置格式错误、`runner` 不是表或合并结果校验失败时抛出 `ValueError`。每次返回独立的配置。

**输入**

```python
load_runner_settings('[runner]\nk = 5\ntrace = true\n', {"k": 2})
```

**输出**

```python
{"backend": "replay", "k": 2, "trace": True}
```

<a name="q37"></a>
### Q37 · 生成带校验值的索引快照

沿用 Q33 的文件操作环境。本题由输入生成快照，可以直接创建测试文件。

实现 `save_snapshot(path, records)`。`records` 是列表，元素为含 `id` 和 `title` 两个字符串字段的字典，编号唯一。目标目录已存在。

1. 按 `id` 升序排列记录，以无 BOM 的 UTF-8 写入 JSON，每条记录中的键按字母顺序排列。保留原字符，分隔符使用 `,` 和 `:`，不用缩进，末尾恰好一个换行符 `\n`。
2. 返回写入内容的 SHA-256 十六进制字符串。相同记录以不同顺序提交时，生成的文件和校验值应一致。
3. 用同目录的临时文件接收完整内容，再替换目标文件。替换失败时保留旧文件，清理临时文件并向调用者传递异常。关闭写入句柄后再替换，以便在 Windows 上测试。

**输入**

```python
save_snapshot(
    "snapshot.json", [{"title": "RAG", "id": "b"}, {"id": "a", "title": "索引"}]
)
```

**输出**

```text
a3049bf9b91296842f721af5a4d9eeaa6e29d3ae12e7a0d62a658f32a1936649
```

`snapshot.json` 的内容如下，含行末换行。

```json
[{"id":"a","title":"索引"},{"id":"b","title":"RAG"}]
```

<a name="q38"></a>
### Q38 · 仅在内容一致时载入快照

实现 `load_snapshot_bytes(content, expected_digest)`，接收 Q37 生成的原始字节和 SHA-256 小写十六进制字符串。先按原始字节核对，再读取 UTF-8 JSON，返回 Q37 的记录列表。校验值不一致、编码错误或内容不符合 Q37 的记录格式时抛出 `ValueError`。编号必须唯一，记录顺序沿用文件顺序。

**输入**

```python
load_snapshot_bytes(
    b"[]\n",
    "37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570",
)
```

**输出**

```python
[]
```

<a name="q39"></a>
### Q39 · 批次更新检索索引

Q37 将一批结果写成文件，本题将一批资料写入可查询的存储。

实现 `update_index(db, rows)`。`db` 是由调用者提供的 SQLite 连接，调用时无未提交事务。连接内已经存在 `documents(id TEXT PRIMARY KEY, title TEXT NOT NULL)`。每个输入项是 `(id, title)`，均须为至少含一个非空白字符的字符串。合法字段保留原文。

- 已存在的 `id` 更新标题，新 `id` 插入。同一批次的重复 `id` 以最后一次为准。批次之外的行保留。
- 一批要么全部成功，要么恢复至调用前的数据。输入不合法时抛出 `ValueError`，数据库写入错误保留为 SQLite 异常。
- 成功后提交，返回整张表按 `id` 升序排列的 `(id, title)` 列表。函数返回后连接仍可使用。

**输入**

```python
# db 中已有 ("a", "旧标题") 和 ("z", "保留")
update_index(db, [("b", "第一版"), ("a", "新标题"), ("b", "第二版")])
```

**输出**

```python
[("a", "新标题"), ("b", "第二版"), ("z", "保留")]
```

---

<a name="stage-4"></a>
## 四、可组合的程序部件

先熟悉可迭代对象、异常和类型标注。开始 Q50 前，可先练习用 `async def` 定义一个返回常量的操作，用 `asyncio.run` 调用它，再试着等待两个操作。完成单个等待和结果顺序后再实现并发上限与取消。

<a name="q40"></a>
### Q40 · 按需交付批次

把 Q29 那样只能读取一次的输入交给本题，按处理能力逐批消费。

实现 `batched(records, size)`。输入 `records` 可来自无限或只能读一遍的数据源。每次交付一个最多含 `size` 项的元组，最后不足一批时原样交付。创建结果时不读取源记录，依次索取批次时只读取形成当前批次所需的元素。空输入不产生任何批次。`size` 必须是正整数，否则在调用 `batched` 时抛出 `ValueError`。

**输入**

```python
from itertools import count

batches = batched(count(10), 3)
next(batches)
next(batches)
```

**输出**

```python
(10, 11, 12)
(13, 14, 15)
```

<a name="q41"></a>
### Q41 · 合并两个有序的资料来源

实现 `merge_hits(left, right)`。两个输入均为最多只能读取一遍的 `(分数, 编号)` 序列，各自按分数降序、编号升序排列。逐项交付合并结果，保留重复项，完全相同的项优先交付左侧。创建结果时不读取输入，开始读取后每个来源最多预读一项尚未交付的记录。允许一侧为空或无限长。

**输入**

```python
list(merge_hits(iter([(9, "d1"), (4, "d3")]), iter([(7, "d2"), (4, "d2")])))
```

**输出**

```python
[(9, "d1"), (7, "d2"), (4, "d2"), (4, "d3")]
```

<a name="q42"></a>
### Q42 · 识别同一处原文引用

提供 `ChunkRef(doc_id, start, stop)`，支持读取这三个属性。编号是非空字符串，两个位置都须满足 `type(x) is int`，且 `0 ≤ start < stop`，否则抛出 `ValueError`。对象创建后字段不可修改。三个字段都相同的引用相等，且作为字典键时可互相查找。将引用转成字符串时得到 `doc_id[start:stop]`，对其取长度得到覆盖的字符数。

**输入**

```python
a = ChunkRef("guide", 2, 5)
b = ChunkRef("guide", 2, 5)
a == b, {a: "rag"}[b], len(a), str(a)
```

**输出**

```python
(True, "rag", 3, "guide[2:5]")
```

<a name="q43"></a>
### Q43 · 将资料片段和出处一起传递

提供 `Chunk(ref, source)`，复用 Q42 的 `ChunkRef`。`source` 是完整原文。若 `ref.stop` 超过原文长度，构造时抛出 `ValueError`。可读取 `chunk.text` 获取该引用覆盖的文字。调用 `to_record()` 每次返回一份独立字典，包括编号、起点、终点和文字，供写入索引。

**输入**

```python
chunk = Chunk(ChunkRef("guide", 2, 5), "abcdef")
chunk.text, chunk.to_record()
```

**输出**

```python
("cde", {"id": "guide", "start": 2, "stop": 5, "text": "cde"})
```

<a name="q44"></a>
### Q44 · 让同一入口支持两种检索来源

前面已经可以独立生成候选，本题让调用者替换产生候选的对象。

实现 `build_context(query, *, retriever, k=3)`。调用者提供的检索对象须有 `search(query, *, limit)`，返回依次交付 `(编号, 片段)` 的结果。用同一个入口支持内存检索和测试替身。清除查询的首尾空白后，把查询和 `k` 交给检索对象。返回按检索顺序排列的字符串列表，每项为 `[编号] 片段`。检索对象至多被调用一次，最多取前 `k` 项。空查询或 `k ≤ 0` 时直接返回空列表。给入口补全类型标注，使调用者能通过类型检查发现替身缺少方法或参数名不匹配。类型验收命令见 [类型契约](CONTRACTS.md#typecheck)。

**输入**

```python
# fake.search("索引", limit=1) 记录调用参数，并依次交付 ("d2", "建立索引")。
build_context(" 索引 ", retriever=fake, k=1)
```

**输出**

```python
["[d2] 建立索引"]
```

`fake` 收到一次调用，查询为 `"索引"`，`limit` 为 `1`。

<a name="q45"></a>
### Q45 · 约定模型下一步的动作格式

实现 `parse_action(raw)`，接收一行待解析的 JSON 文本，返回可供工具执行过程使用的动作字典。动作只允许两种结构。`call` 必须且只能提供 `type`、非空字符串 `name` 和对象 `arguments`。`final` 必须且只能提供 `type` 和字符串 `text`，允许空文本。未知动作、额外字段、类型错误和非法 JSON 都抛出 `ValueError`。`arguments` 的具体键和值由工具执行时检查。标注返回类型，使静态类型检查器能根据 `type` 区分两类字典成员。类型验收命令见 [类型契约](CONTRACTS.md#typecheck)。

**输入**

```python
parse_action('{"type":"call","name":"sum_units","arguments":{"a":2,"b":3}}')
parse_action('{"type":"final","text":42}')
```

**输出**

第一次返回 `{"type": "call", "name": "sum_units", "arguments": {"a": 2, "b": 3}}`。第二次抛出 `ValueError`。

<a name="q46"></a>
### Q46 · 临时替换会话配置

实现 `temporary_settings(settings, overrides)`，支持用 `with` 临时更新原字典 `settings`。进入时应用 `overrides` 中的键值，离开时恢复这些键的旧值。原先不存在的键在离开时移除，值原本为 `None` 的键保留。作用域内改动未被覆盖的键时，改动保留。支持嵌套使用，且作用域中的异常最终由调用者收到。恢复只涉及键绑定，输入值可假定为不可变对象。

**输入**

```python
config = {"k": 3, "note": None}
with temporary_settings(config, {"k": 1, "note": "demo", "trace": True}):
    print(sorted(config.items()))
    with temporary_settings(config, {"k": 2}):
        print(config["k"])
    print(config["k"])
print(sorted(config.items()))
```

**输出**

```text
[('k', 1), ('note', 'demo'), ('trace', True)]
2
1
[('k', 3), ('note', None)]
```

<a name="q47"></a>
### Q47 · 复用重复查询的结果

实现 `cache_query(fn)`。返回的对象可按原函数的方式调用，保留名称、文档字符串及通过 `inspect.signature` 读取的签名。将实参与原函数形参对应，并补齐缺省值后，如果参数相同，就复用上次成功返回的值。合法输入限于可哈希的普通形参值，原函数没有可变数量的位置或具名参数。即使返回值是 `None` 也应缓存，抛出异常的调用允许下次重新执行。两次独立包装得到各自的缓存。

**输入**

```python
def fetch(query, limit=2):
    print("fetch", query, limit)
    return None

cached = cache_query(fetch)
cached("rag")
cached(query="rag", limit=2)
print(cached.__name__)
```

**输出**

```text
fetch rag 2
fetch
```

<a name="q48"></a>
### Q48 · 重试临时失败的操作

实现 `run_with_retry(operation, *, attempts, delay, wait)`。`operation` 是无参操作。`attempts` 是正整数，包含第一次调用，`delay` 是非负有限秒数。成功时直接返回值，包括 `False` 和 `None`。只有 `TimeoutError` 可以重试，且只在还有尝试机会时调用 `wait`。第 i 次失败后的等待秒数为初始 `delay` 乘以 2 的 i−1 次方，第一次失败取 i=1。耗尽次数时传回最后一次异常，其他异常直接传回。测试可传入只记录秒数的 `wait`。

**输入**

```python
# op() 的三次行为依次为抛出 TimeoutError、抛出 TimeoutError、返回 False。
delays = []
result = run_with_retry(op, attempts=4, delay=0.5, wait=delays.append)
result, delays
```

**输出**

```python
(False, [0.5, 1.0])
```

<a name="q49"></a>
### Q49 · 在剩余时间内安排下一次请求

实现 `plan_retry(status, attempt, retry_after, remaining)`。`attempt` 是刚失败的尝试编号，范围为 1 至 8。`remaining` 是非负的剩余秒数。仅对 HTTP 429 和 503 计划下一次尝试。`retry_after` 去掉首尾空白后若只含 ASCII 数字，就使用它表示的秒数。缺少这个值或格式不符时，沿用 Q48 初始延迟 0.5 秒的等待规则。只有等待时间严格小于剩余时间时，才返回等待秒数，否则返回 `None`。

**输入**

```python
plan_retry(429, 1, " 3 ", 2)
plan_retry(503, 2, "later", 4)
```

**输出**

```python
None
1.0
```

<a name="q50"></a>
### Q50 · 同时查询多个来源

把 Q48 那样的调用扩展为多个独立请求，每个请求的结果仍能按输入对账。

实现可等待的 `fetch_all(keys, fetch, *, limit)`。`keys` 是字符串列表，`fetch(key)` 是由调用者提供的可等待操作。任何时刻尚未完成的 `fetch` 至多有 `limit` 个，`limit` 为正整数。返回结果按 `keys` 的顺序排列，重复的键按独立请求处理。

- 成功结果记为 `(key, "OK", value)`，返回 `None` 也算成功。
- 普通异常记为 `(key, "ERROR", 异常类名)`，其他请求继续处理。
- 调用方取消整个调用时，已启动但未完成的操作均收到取消，尚未启动的操作不再执行。等待清理完成，再把取消传回调用方。

**输入**

```python
# fake_fetch 对 a 延迟后返回 10，对 b 立即抛出 TimeoutError，对 c 返回 None。
await fetch_all(["a", "b", "c"], fake_fetch, limit=2)
```

**输出**

```python
[("a", "OK", 10), ("b", "ERROR", "TimeoutError"), ("c", "OK", None)]
```

<a name="q51"></a>
### Q51 · 为并发请求分别计时

实现可等待的 `fetch_with_deadline(keys, fetch, *, limit, timeout, timeout_scope=None)`。复用 Q50 的并发上限和结果顺序。每次真正启动 `fetch` 时开始计算该请求的超时，等待空闲名额的时间不计入。`timeout` 是正的有限秒数。请求超时或抛出 `TimeoutError` 时，输出 `(key, "TIMEOUT", None)`。其余成功、异常和调用方取消的行为沿用 Q50。函数返回前，应等待超时请求完成取消清理。传入 `timeout_scope` 时，用它替换默认的 `asyncio.timeout`。测试可注入立即超时的上下文管理器，无需计真实时间。

**输入**

```python
# fake_scope 首次进入立即超时，第二次允许 fake_fetch 返回 7。
await fetch_with_deadline(["slow", "fast"], fake_fetch, limit=1, timeout=1, timeout_scope=fake_scope)
```

**输出**

```python
[("slow", "TIMEOUT", None), ("fast", "OK", 7)]
```

<a name="q52"></a>
### Q52 · 把服务端故障转成统一错误码

实现 `classify_http(status, *, transport_error=None, valid_body=True)`。只要 `transport_error` 不是 `None` 就优先处理它。`"timeout"` 和 `"connection"` 分别返回 `TIMEOUT`、`UNAVAILABLE`，其他值（包括空字符串）返回 `INVALID_RESPONSE`。此时忽略 `status`。没有传输错误时，`status` 是 HTTP 状态整数。按 [错误表](CONTRACTS.md#cli) 映射。其余非 2xx 或响应体格式错误返回 `INVALID_RESPONSE`。成功且响应体有效时返回 `None`。

**输入**

```python
[
    classify_http(429),
    classify_http(None, transport_error="timeout"),
    classify_http(200, valid_body=False),
    classify_http(200),
]
```

**输出**

```python
["UNAVAILABLE", "TIMEOUT", "INVALID_RESPONSE", None]
```

---

<a name="stage-5"></a>
## 五、项目实战

先能用 `python -m 包名` 调用一个已创建的包，再完成各题的小验收。目录骨架只列文件职责，接口、报文、错误和输出流统一见 [项目契约](CONTRACTS.md)。

<a name="q53"></a>
### Q53 · 可更新的本地资料目录

提供 `python -m catalog`。包至少有导出接口的 `catalog/__init__.py` 和处理命令的 `catalog/__main__.py`。用 [资料目录](datasets/Q53_catalog.txt) 验收。

1. `import 文件 --db 路径` 读取 UTF-8 文本。跳过空白行和去掉行首空白后以 `#` 开头的行。前两个 `|` 依次分隔编号、标题和正文。去掉字段首尾空白，空字段报 `INVALID_ROW N`。重复编号取最后一条。
2. 用 [指定表结构](CONTRACTS.md#storage) 建库，创建缺失的父目录。参考 Q39 的批次写入语义。一个批次整体提交，覆盖已有编号，保留本批未出现的资料。成功输出 `{"imported":不同编号数}`。
3. `find 查询 --db 路径` 在标题或正文做字面子串匹配。查询先去掉首尾空白，三者用相同 Unicode 大小写折叠。空查询返回空列表。返回按编号升序排列的 `id` 和 `title`。缺库时按错误表退出并且不建库。

**输入**

```text
python -m catalog import datasets/Q53_catalog.txt --db build/q53.sqlite3
python -m catalog find "索引" --db build/q53.sqlite3
```

**输出**

```json
{"imported":3}
[{"id":"d01","title":"重建索引"},{"id":"d03","title":"检索排序"}]
```

再用含「先写一条有效记录，再写一条无效记录」的输入验收，查询结果应维持原样。重复导入、百分号字面查询和缺库的细节见 [公开样例](tests/samples.json)。

<a name="q54"></a>
### Q54 · 把资料目录导出为可重复加载的快照

给 Q53 增加 `export --db 路径 --out 路径`。每项输出 `id` 和 `text`，其中 `text` 为标题、一个换行符和正文。根对象包含按编号升序排列的 `documents` 和空的 `evaluation`。按 Q37 的规则写稳定字节，重复导出相同字节时跳过写入。目标父目录可按需创建。导出接口和资料编号规则见 [资料契约](CONTRACTS.md#storage)。

**输入**

```text
已有数据库 build/q54.sqlite3，其中只有 d1，标题为 Index，正文为 rebuild index。
python -m catalog export --db build/q54.sqlite3 --out build/q54.json
python -m catalog export --db build/q54.sqlite3 --out build/q54.json
```

**输出**

```json
{"exported":1,"changed":true}
{"exported":1,"changed":false}
```

文件内容如下，末尾一个换行符。

```json
{"documents":[{"id":"d1","text":"Index\nrebuild index"}],"evaluation":[]}
```

<a name="q55"></a>
### Q55 · 给本地问答附上可核对的出处

实现 `python -m local_rag`。使用 [资料与评测集](datasets/Q55_rag.json) 或 Q54 的快照。根对象的 `_comment` 是元数据。包提供 [资料契约](CONTRACTS.md#storage) 中的加载、搜索、问答和评估接口。

- `search 查询 --dataset 文件 --k 正整数`。沿用 Q13–Q15 的分词、打分和排序。以查询与资料共有的不同词数计分，舍弃零分，再按分数降序、编号升序取前 `k` 项。可用 Q21 的清单预筛选。
- `ask 查询 --dataset 文件 --k 正整数`。取首条结果的完整原文和编号。无结果输出 `{"answer":null,"citations":[]}`。
- `evaluate --dataset 文件 --k 正整数 [--details]`。对有关联标注的查询取召回率的平均值 `recall_at_k`。对无相关标注的查询统计返回空结果的比例 `empty_accuracy`。对产生引用的查询取引用精度的平均值 `citation_precision`，单条精度为引用中属于相关标注的比例。分组为空时输出 `null`，数值按四舍五入到四位小数。
- `--details` 附加 `queries`，按评测原顺序逐项输出 `query`、`retrieved_ids`、`relevant_ids`、`citations` 和 `citation_precision`。无引用时单条精度为 `null`。

**输入**

```text
python -m local_rag search "search index rebuild" --dataset datasets/Q55_rag.json --k 2
python -m local_rag ask "search index rebuild" --dataset datasets/Q55_rag.json --k 2
python -m local_rag evaluate --dataset datasets/Q55_rag.json --k 1
```

**输出**

```json
[{"id":"d03","score":3},{"id":"d04","score":2}]
{"answer":"search index rebuild command","citations":["d03"]}
{"recall_at_k":0.7778,"empty_accuracy":0.6667,"citation_precision":0.8}
```

`--details` 的最后一项如下。查询命中了词，但语料没有相关资料。这次引用精度为 0。

```json
{"query":"search radar","retrieved_ids":["d03"],"relevant_ids":[],"citations":["d03"],"citation_precision":0}
```

<a name="q56"></a>
### Q56 · 记录一次检索排序的变化

在 Q55 中加入 `candidate` 策略。查询至少有两个词且完整词序列在正文的词序列中连续出现时，在 Q55 原分数上加 2。沿用 Q55 的并列排序；原策略命名为 `baseline`。

提供 `compare_rankings(relevant, baseline, candidate, k)`。三个字典均从查询编号映射到无重复的资料编号列表。以 `relevant` 中的查询编号为准。缺少的结果视为空。分别取两种策略的前 `k` 项，计算命中的相关资料数。返回命中数提高数 `improved`、下降数 `regressed` 和 `changes`。变化按查询编号升序，每项含 `id`、`before` 和 `after`。

添加 `python -m local_rag compare --dataset 文件 --k 正整数`。对随题评测按顺序分配 `q0001`、`q0002` 等编号，执行两种策略，再输出对比结果。

**输入**

```text
python -m local_rag compare --dataset datasets/Q55_rag.json --k 1
```

**输出**

```json
{"improved":1,"regressed":0,"changes":[{"id":"q0011","before":0,"after":1}]}
```

<a name="q57"></a>
### Q57 · 能回放的工具调用 Agent

实现 `python -m tool_agent run --dataset 文件 --case 编号 --max-steps 正整数`。用 [模拟会话](datasets/Q57_agent.json) 和 [Agent 契约](CONTRACTS.md#agent) 验收。

1. 读取指定会话。按顺序取动作，每个动作消耗一步。动作结构沿用 Q45。
2. 程序只执行约定的两个工具。轨迹项为 `{"tool":名称,"result":工具结果}`，未知工具和参数错误也加入轨迹。有剩余步数时，把最新轨迹项传入下一轮。
3. `final` 立即返回 `status="ok"`、`answer` 和 `trace`。步数用尽、回放提前耗尽和动作无效按 [错误表](CONTRACTS.md#cli) 处理。

**输入**

```text
python -m tool_agent run --dataset datasets/Q57_agent.json --case recover --max-steps 4
```

**输出**

```json
{"status":"ok","answer":"每日备份一次。","trace":[{"tool":"calendar","result":{"error":"UNKNOWN_TOOL"}},{"tool":"lookup_policy","result":{"value":"每日备份一次。"}}]}
```

| 同一命令的 `--case` | 步数 | 预期 |
| --- | --- | --- |
| `lookup` | 4 | 返回「在账户门户中重置密码。」，轨迹含一次成功的 `lookup_policy` |
| `bad_args` | 4 | 首次 `sum_units` 得 `BAD_ARGS`，第二次得 15，回答「共 15 个单位。」 |
| `short` | 4 | 退出 1，stderr 为 `REPLAY_EXHAUSTED` |
| `invalid_action` | 4 | 退出 1，stderr 为 `INVALID_RESPONSE` |
| `recover` | 1 | 退出 1，stderr 为 `STEP_LIMIT` |

<a name="q58"></a>
### Q58 · 让回放在暂停后继续

给 Q57 的 `run` 增加 `--pause-after 正整数 --state 路径`。两项一起提供。达到暂停步数且仍有预算和动作时，返回 `status="paused"`，按 [状态契约](CONTRACTS.md#agent) 保存状态。可正常结束时保存终态。添加 `resume --state 路径`，独立读取状态并执行剩余动作。恢复终态直接返回已保存结果。保存失败时旧状态仍可读。

**输入**

```text
python -m tool_agent run --dataset datasets/Q57_agent.json --case recover --max-steps 4 --pause-after 1 --state build/q58.json
python -m tool_agent resume --state build/q58.json
```

**输出**

```json
{"status":"paused","answer":null,"trace":[{"tool":"calendar","result":{"error":"UNKNOWN_TOOL"}}]}
{"status":"ok","answer":"每日备份一次。","trace":[{"tool":"calendar","result":{"error":"UNKNOWN_TOOL"}},{"tool":"lookup_policy","result":{"value":"每日备份一次。"}}]}
```

再次恢复得到相同的成功结果。把状态文件内容改为 `{` 再恢复，退出 1 并写 `INVALID_STATE`。模拟替换失败时，退出 1 并写 `IO_ERROR`，原文件字节保持一致。

<a name="q59"></a>
### Q59 · 给问答和 Agent 切换模型来源

提供 `python -m assistant_cli`，包根文件导出 [规定接口](CONTRACTS.md#transport)，命令入口放在 `assistant_cli/__main__.py`。后端选择 `replay`、`ollama`、`deepseek` 或 `qwen`，默认回放。

1. 先接通 `ask 查询 --dataset 文件 --k 正整数` 和 `agent --dataset 文件 --case 编号 --max-steps 正整数`。回放复用 Q55 和 Q57。
2. 按 [调用指南](MODEL_CALLS.md) 接入三种模型后端。百炼使用北京地域，地区和地址不符时在传输前报 `INVALID_CONFIG`。用 Q16/Q17/Q44 组织证据，用 Q18/Q19 按 [证据契约](CONTRACTS.md#evidence) 验证回答。无可用证据时直接返回空答案。Agent 用同一工具循环并回传原生协议规定的工具结果。用 [请求和响应样例](datasets/Q59_backends.json) 比对 URL、请求头、消息、工具定义和下一轮回传。
3. 按 Q48/Q49 的等待约定重试本题允许的暂时性失败，按 Q52 映射最终错误。并发入口复用 Q50/Q51，每项保留输入顺序和单独计时。自动验收只注入模拟传输与时钟。

**输入**

```text
python -m assistant_cli ask "no matching vocabulary" --dataset datasets/Q55_rag.json --k 2
```

**输出**

```json
{"answer":null,"citations":[]}
```

用固定响应验收三个模型后端。相同的问答请求得到 `{"answer":"search index rebuild command [doc:d03]","citations":["d03"]}`，两轮工具请求得到一次成功的 `lookup_policy`。模拟 401 时退出 1 并写 `AUTH_FAILED`。模型给出正确引用但改写了证据时写 `INVALID_RESPONSE`。无证据的请求次数为 0。

<a name="q60"></a>
### Q60 · 把资料、检索和工具调用串在一起

提供 `python -m assistant_suite run --input 文件 --workdir 目录 --query 查询 --k 正整数 [--strategy baseline|candidate] [--backend 后端]`。默认 `baseline` 和 `replay`。入口放在 `assistant_suite/__main__.py`。

1. 复用 Q53/Q54，工作目录内写 `catalog.sqlite3` 和 `index.json`。先导入，再导出。失败时沿用错误表。导入提交后，后续失败仍保留已提交资料，下次运行重新导出。重复导入相同资料且索引内容相同，快照不重写。
2. 加载快照，注册单个本地工具 `find_docs(query)`。该工具只接受 `query`，且值须等于本次查询，其他参数返回 `BAD_ARGS`。工具返回 Q55 的候选和分数，支持 Q56 的策略切换。回放固定执行一次工具并返回首项原文。
3. 真实后端通过 Q59 的 `run_agent` 调用该工具，最多取四轮模型动作。按 [证据契约](CONTRACTS.md#evidence) 生成首轮问题，核验最终动作的 `text`。至少有一次成功的 `find_docs` 才能返回模型回答。若本地无正分候选或预算内无证据，直接返回空答案，轨迹只记一次本地 `find_docs` 的实际结果，跳过网络。公开验收通过 [包级接口](CONTRACTS.md#transport) 注入模拟传输。

**输入**

```text
python -m assistant_suite run --input datasets/Q60_workflow.txt --workdir build/q60 --query "search rebuild" --k 1 --backend replay
```

**输出**

```json
{"indexed":2,"snapshot_changed":true,"answer":"Rebuild index\nsearch index rebuild command","citations":["d01"],"trace":[{"tool":"find_docs","result":{"value":[{"id":"d01","score":2}]}}]}
```

同一工作目录再次执行，上述结果只有 `snapshot_changed` 变为 `false`。再导入 `d01|Rebuild index|search index rebuild safely`，标志回到 `true`，回答保留更新后的完整原文。对 `"no matching vocabulary"` 查询时，`answer=null`、`citations=[]`，轨迹中的工具值为 `[]`，且不会创建网络请求。
