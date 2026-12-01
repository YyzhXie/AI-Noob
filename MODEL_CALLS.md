# 模型调用指南

[题集](EXERCISES.md#q59) · [网络与工具契约](CONTRACTS.md#transport) · [模拟请求和响应](datasets/Q59_backends.json)

Q59 和 Q60 默认使用 `replay`。题目、随题数据和公开判分均可离线使用。真实模型联调需显式选择下表的后端。模型和接口按 2026-11-29 的官方资料核对。

| 后端 | 模型、地址和配置 | 请求参数 |
| --- | --- | --- |
| `replay` | 固定回放，无配置 | 不发请求 |
| `ollama` | `qwen3:0.6b`，`http://127.0.0.1:11434/api/chat`，无密钥 | `stream: false`、`think: false` |
| `deepseek` | `deepseek-flash`，`https://api.deepseek.com/chat/completions`，读取 `DEEPSEEK_API_KEY` | `stream: false`、`thinking: {"type":"disabled"}` |
| `qwen` | `qwen3-235b-a22b-instruct-2507`，阿里云百炼华北 2（北京），读北京工作空间的 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_BASE_URL` | `stream: false`，该 Instruct 型号使用非思考模式 |

请求体还包含 `model` 和 `messages`。Agent 请求加入本地工具定义 `tools`。云端采用 Chat Completions 报文，两款型号均有公开权重。百炼北京地域支持本题所用型号的工具调用。[DeepSeek 中文接口](https://api-docs.deepseek.com/zh-cn/api/create-chat-completion/) · [DeepSeek 更新日志](https://api-docs.deepseek.com/zh-cn/updates/) · [百炼型号能力](https://help.aliyun.com/zh/model-studio/qwen3-235b-a22b-instruct-2507)

## 本地 Ollama

已有 `qwen3:0.6b` 时直接复用。需要首次准备时，可在魔搭获取 Qwen 团队发布的 `Qwen3-0.6B-Q8_0.gguf`（约 639 MB），或使用该文件的本地副本。将 `Modelfile` 放在 GGUF 文件同目录，内容为 `FROM ./Qwen3-0.6B-Q8_0.gguf`。[魔搭模型页](https://www.modelscope.cn/models/Qwen/Qwen3-0.6B-GGUF/summary) · [Ollama 本地导入](https://docs.ollama.com/import)

首次启动服务前，给 Ollama 服务进程设置 `OLLAMA_NO_CLOUD=1`，让推理留在本机。如果手动启动，先退出已占用该端口的 Ollama 实例，再在 PowerShell 运行以下命令。已运行的实例需要重启后才能读取新设置。[Ollama 本地模式](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features)

```powershell
$env:OLLAMA_HOST = "127.0.0.1:11434"
$env:OLLAMA_NO_CLOUD = "1"
ollama serve
```

另开终端，将 `OLLAMA_HOST` 设为相同的本机地址。只在模型尚未安装时，从 GGUF 所在目录运行 `ollama create qwen3:0.6b -f Modelfile`。回到仓库根目录后，执行下方命令。练习 Agent 时同时确认能力列表包含工具调用。模型或工具能力尚未就绪时，可用 `replay` 验收整套流程。

```powershell
$env:OLLAMA_HOST = "127.0.0.1:11434"
ollama show qwen3:0.6b
python -m assistant_cli ask "search index rebuild" --dataset datasets/Q55_rag.json --k 2 --backend ollama
```

从响应的 `message` 取正文或工具请求。工具参数是对象。下一轮先保留原助手消息，再追加带 `tool_name` 的工具结果消息。

## 远程 API

在 PowerShell 7 会话中按所选后端设置密钥。需要明确地域时，使用百炼华北 2（北京）的工作空间和同地域密钥。用自己的工作空间 ID 替换 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` 中的占位符，程序追加 `/chat/completions`。DeepSeek 使用中文官方文档列出的固定 API 地址，文档未提供可选地域地址。[百炼中国站接口](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions) · [DeepSeek 中文接入](https://api-docs.deepseek.com/zh-cn/)

```powershell
$env:DEEPSEEK_API_KEY = Read-Host 'DeepSeek API 密钥' -MaskInput
python -m assistant_cli agent --dataset datasets/Q57_agent.json --case lookup --max-steps 4 --backend deepseek
```

```powershell
$env:DASHSCOPE_BASE_URL = Read-Host '百炼华北 2（北京）工作空间基地址'
$env:DASHSCOPE_API_KEY = Read-Host '北京地域的百炼 API 密钥' -MaskInput
python -m assistant_cli agent --dataset datasets/Q57_agent.json --case lookup --max-steps 4 --backend qwen
```

云端从 `choices[0].message` 取正文或工具请求。工具参数需要解码为对象。下一轮保留原助手消息，再追加带原 `tool_call_id` 的结果消息。连接失败按契约返回错误，后端选择由学习者决定。下面的离线判分命令可以在断网时运行。

```text
python tools/grade.py Q59 --root .
```
