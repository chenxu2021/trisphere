"""
AI 导师模块 — 集成大语言模型，提供智能答疑与学习辅助
支持：OpenAI API / Claude API 接口
"""

from typing import List, Dict, Optional
import json
import os
import subprocess
import sys

from ..core import Discipline, Storage


class AITutor:
    """AI 导师 — 基于大模型的学习助手"""

    def __init__(self, storage: Storage = None,
                 provider: str = "openai",
                 model: str = None):
        self.storage = storage or Storage()
        self.provider = provider
        self.model = model or self._default_model(provider)
        self.config = self._load_config()
        self.conversation_history: List[Dict] = []

    def _default_model(self, provider: str) -> str:
        models = {
            "openai": "gpt-4",
            "claude": "claude-3-5-sonnet-20241022",
            "custom": "gpt-4",
        }
        return models.get(provider, "gpt-4")

    def _load_config(self) -> Dict:
        config = self.storage.load_json("ai_tutor_config.json", {})
        if not config:
            config = {
                "provider": self.provider,
                "model": self.model,
                "api_key_env": "OPENAI_API_KEY",
                "temperature": 0.7,
                "max_tokens": 2000,
                "system_prompt": self._default_system_prompt(),
            }
            self.storage.save_json("ai_tutor_config.json", config)
        return config

    def _default_system_prompt(self) -> str:
        return """你是一位精通数学、自然科学和计算机科学三科的 AI 导师。
你的教学风格遵循费曼学习法 — 用最简洁的直觉解释复杂概念。

回答原则：
1. 先给直觉（"用一句话解释"）
2. 再给数学形式（精确表述）
3. 最后给代码/实验（如果适用）
4. 指出跨学科联系

你面对的学习者正在执行 Trisphere（三域）计划：
- Phase 1: 奠基 · 建立底层认知
- Phase 2: 深化 · 三科交汇
- Phase 3: 融通 · 创造整合
- Phase 4: 突破 · 前沿探索

请根据提问者的阶段调整回答的深度。"""

    @property
    def api_key(self) -> Optional[str]:
        env_var = self.config.get("api_key_env", "OPENAI_API_KEY")
        return os.environ.get(env_var)

    def ask(self, question: str, discipline: str = None,
            phase: int = None, context: str = None) -> str:
        """
        向 AI 导师提问
        如果配置了 API key，调用远程大模型
        否则返回教学指引
        """
        if self.api_key:
            return self._call_ai_api(question, discipline, phase, context)
        else:
            return self._teaching_guide(question, discipline, phase)

    def _call_ai_api(self, question: str, discipline: str = None,
                     phase: int = None, context: str = None) -> str:
        """调用远程 AI API"""
        from ..core import PHASES, Discipline

        # 构建 prompt
        system = self.config.get("system_prompt", self._default_system_prompt())

        if discipline:
            disc_label = Discipline.LABELS.get(discipline, discipline)
            system += f"\n当前学科：{disc_label}"
        if phase:
            phase_info = PHASES.get(phase, {})
            system += f"\n当前阶段：{phase_info.get('name', f'阶段{phase}')}"
        if context:
            system += f"\n额外上下文：{context}"

        messages = [
            {"role": "system", "content": system},
            *self.conversation_history[-10:],
            {"role": "user", "content": question},
        ]

        if self.provider == "openai":
            return self._call_openai(messages)
        elif self.provider == "claude":
            return self._call_claude(messages)
        else:
            return self._call_custom_api(messages)

    def _call_openai(self, messages: List[Dict]) -> str:
        """调用 OpenAI API（通过 subprocess 调用 curl）"""
        import json

        api_key = self.api_key
        payload = json.dumps({
            "model": self.config.get("model", "gpt-4"),
            "messages": messages,
            "temperature": self.config.get("temperature", 0.7),
            "max_tokens": self.config.get("max_tokens", 2000),
        })

        try:
            result = subprocess.run(
                ["curl", "-s",
                 "https://api.openai.com/v1/chat/completions",
                 "-H", f"Authorization: Bearer {api_key}",
                 "-H", "Content-Type: application/json",
                 "-d", payload],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                reply = data["choices"][0]["message"]["content"]
                # 保存对话历史
                self.conversation_history.append(
                    {"role": "user", "content": messages[-1]["content"]}
                )
                self.conversation_history.append(
                    {"role": "assistant", "content": reply}
                )
                return reply
            else:
                return f"[API 调用失败] {result.stderr}"
        except Exception as e:
            return f"[API 错误] {str(e)}"

    def _call_claude(self, messages: List[Dict]) -> str:
        """调用 Claude API"""
        import json

        # 转换为 Claude 消息格式
        claude_messages = []
        for m in messages:
            if m["role"] != "system":
                claude_messages.append(m)

        system_content = None
        for m in messages:
            if m["role"] == "system":
                system_content = m["content"]
                break

        payload = json.dumps({
            "model": self.config.get("model", "claude-3-5-sonnet-20241022"),
            "max_tokens": self.config.get("max_tokens", 2000),
            "system": system_content or self._default_system_prompt(),
            "messages": claude_messages,
            "temperature": self.config.get("temperature", 0.7),
        })

        try:
            result = subprocess.run(
                ["curl", "-s",
                 "https://api.anthropic.com/v1/messages",
                 "-H", f"x-api-key: {self.api_key}",
                 "-H", "anthropic-version: 2023-06-01",
                 "-H", "Content-Type: application/json",
                 "-d", payload],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                reply = data["content"][0]["text"]
                self.conversation_history.append(
                    {"role": "user", "content": messages[-1]["content"]}
                )
                self.conversation_history.append(
                    {"role": "assistant", "content": reply}
                )
                return reply
            else:
                return f"[API 调用失败] {result.stderr}"
        except Exception as e:
            return f"[API 错误] {str(e)}"

    def _call_custom_api(self, messages: List[Dict]) -> str:
        """调用自定义 API（兼容 OpenAI 格式）"""
        return self._call_openai(messages)

    def _teaching_guide(self, question: str, discipline: str = None,
                        phase: int = None) -> str:
        """在没有 API key 时的教学指引"""
        from ..core import PHASES, Discipline

        disc_label = Discipline.LABELS.get(discipline, "三科") if discipline else "三科"
        phase_name = PHASES.get(phase, {}).get("name", f"阶段{phase}") if phase else "当前阶段"

        return f"""📚 **Trisphere AI 导师指引**

> **学科：** {disc_label}  |  **阶段：** {phase_name}

**你的问题：** {question}

---

🔑 **自学策略建议：**
1. **费曼学习法**：尝试用最简单的语言解释这个问题
2. **动手实践**：用 Python 写一个小实验/可视化来验证理解
3. **跨学科连接**：想想这个概念在其他学科中的体现

⚙️ **如何启用 AI 问答：**
在环境变量中设置 API key，即可获得 AI 导师的深度解答：
- OpenAI: 设置 `OPENAI_API_KEY`
- Claude: 设置 `ANTHROPIC_API_KEY`

或者直接在终端运行：
```
pip install openai  # 或使用 Trisphere 内建的 curl 调用
set OPENAI_API_KEY=你的key
```

💡 **现在就可以做的三件事：**
1. 把这个概念做成一张 Anki 卡片（`trisphere card add`）
2. 写一段 Python 代码来探索这个问题
3. 记录下来，加入你的知识图谱
"""

    def configure(self, provider: str = None, model: str = None,
                  api_key_env: str = None, temperature: float = None):
        """配置 AI 导师"""
        if provider:
            self.config["provider"] = provider
        if model:
            self.config["model"] = model
        if api_key_env:
            self.config["api_key_env"] = api_key_env
        if temperature is not None:
            self.config["temperature"] = temperature

        self.storage.save_json("ai_tutor_config.json", self.config)
        print(f"✅ AI 导师已配置: {self.config['provider']} / {self.config['model']}")

    def save_conversation(self):
        """保存对话历史"""
        self.storage.save_json(
            f"conversation_{len(self.conversation_history)}.json",
            self.conversation_history
        )
