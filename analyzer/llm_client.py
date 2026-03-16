import os
import json
import urllib.request
import urllib.error

class LLMClient:
    def __init__(self):
        self.api_key = os.environ.get("DASHSCOPE_API_KEY")
        self.api_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        self.model = "qwen-turbo" 

    def generate_explanation(self, code_trace: str) -> str:
        """
        Generates a natural language explanation for the given code trace using Qwen.
        """
        if not self.api_key:
            return "Error: DASHSCOPE_API_KEY not found in environment variables."

        prompt = f"""
你是一位高级安卓架构师/代码审计专家。我将提供一个安卓应用的“目标式意图链”输入，其中包含：
1) 需求描述
2) 上游触发链（UI/入口 -> 锚点）
3) 下游执行链（锚点 -> 业务/数据/回写）
并在每个节点后标注层级与标签（例如 [UI|ui_event]、[Data|network]）。

你的任务是：把“需求 -> 请求链/调用链 -> 回写结果”讲清楚，给出可用于改代码的分析。

输出要求（必须严格按以下标题输出 Markdown）：
1. **场景名称**
2. **链路总览**：用 5-8 行把链路讲成“人能懂”的步骤（不是函数名堆砌）
3. **分层还原**：
   - UI 触发（谁触发、触发条件）
   - 业务编排（核心规则/校验/状态机/分支）
   - 数据与请求（网络/数据库/存储分别做什么、关键输入输出是什么）
   - 结果回写（UI 更新/页面跳转/状态落库）
4. **关键节点清单**：列出 5-10 个关键方法，并解释它们为什么关键（结合标签 network/db/storage/ui_writeback 等）
5. **风险与坑点**：至少覆盖安全/可靠性/可维护性三个维度（结合登录场景可讨论 Token 存储、错误处理、重试等）
6. **最小安全修改点建议**：给出 3-5 个“最小改动但收益高”的修改点（例如增加校验、补充异常处理、拆分职责、增加埋点），并说明影响面

强制证据门禁：
- 只能基于输入链路内容给出结论；无法定位证据时必须写“证据不足”
- 所有结论必须带“证据点”字段（引用链路中的方法名/标签/路径片段）
- 推断必须明确标注“推断”，不得写成事实
输出中禁止臆测代码库中不存在的类/方法/库

输入数据：
{code_trace}
"""
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        data = {
            "model": self.model,
            "input": {
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            "parameters": {
                "result_format": "message"
            }
        }
        
        try:
            req = urllib.request.Request(self.api_url, data=json.dumps(data).encode('utf-8'), headers=headers)
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                
            if 'output' in result and 'choices' in result['output']:
                 return result['output']['choices'][0]['message']['content']
            else:
                 return f"Error parsing response: {result}"
                 
        except urllib.error.HTTPError as e:
            return f"HTTP Error: {e.code} - {e.read().decode('utf-8')}"
        except Exception as e:
            return f"Error: {str(e)}"
