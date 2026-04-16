"""
wikigen parser
Uses LLM to extract structured knowledge fragments from raw text.
"""

import json
import re
from typing import Any, Dict, List, Optional

from wikigen.providers import LLMProvider


SYSTEM_PROMPT_ZH = """你是一个专业的知识提取专家。
你的任务是从给定的文本中提取结构化的知识片段，用于构建个人知识库。

请严格按照以下JSON格式输出，不要输出任何其他内容：
{
  "title": "简洁的知识标题（15字以内）",
  "summary": "核心内容摘要（100-200字）",
  "tags": ["标签1", "标签2", "标签3"],
  "concepts": ["关键概念1", "关键概念2", "关键概念3"],
  "key_points": ["要点1", "要点2", "要点3"],
  "source_type": "article|code|doc|note|url",
  "language": "zh"
}

要求：
- title 简洁明确，能准确反映内容
- summary 保留最核心的信息，语义完整
- tags 3-5个，使用通用技术/领域词汇，小写英文或中文
- concepts 3-8个，提取文中最重要的专业概念/术语
- key_points 3-5个要点，每条20字以内
- source_type 根据内容类型判断"""

SYSTEM_PROMPT_EN = """You are a professional knowledge extraction expert.
Your task is to extract structured knowledge fragments from the given text for building a personal knowledge base.

Output ONLY valid JSON in this exact format, no other text:
{
  "title": "Concise knowledge title (max 60 chars)",
  "summary": "Core content summary (100-200 words)",
  "tags": ["tag1", "tag2", "tag3"],
  "concepts": ["concept1", "concept2", "concept3"],
  "key_points": ["point1", "point2", "point3"],
  "source_type": "article|code|doc|note|url",
  "language": "en"
}

Requirements:
- title: concise and accurately reflects the content
- summary: preserve the most essential information
- tags: 3-5 items, use common technical/domain terms, lowercase
- concepts: 3-8 key technical terms/concepts from the text
- key_points: 3-5 bullet points, max 100 chars each
- source_type: infer from content type"""


def _build_parse_prompt(text: str, language: str = "zh") -> List[Dict[str, str]]:
    """Build the message list for LLM parsing."""
    system_prompt = SYSTEM_PROMPT_ZH if language == "zh" else SYSTEM_PROMPT_EN
    user_content = f"请从以下文本中提取知识片段：\n\n{text}" if language == "zh" else f"Extract knowledge from the following text:\n\n{text}"

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]


def _extract_json(text: str) -> Dict[str, Any]:
    """
    Extract and parse JSON from LLM response.
    Handles markdown code blocks and leading/trailing text.
    """
    # Try direct parse first
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try to extract from markdown code block
    code_block = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if code_block:
        try:
            return json.loads(code_block.group(1))
        except json.JSONDecodeError:
            pass

    # Try to find outermost JSON object
    brace_start = text.find("{")
    brace_end = text.rfind("}")
    if brace_start != -1 and brace_end != -1:
        try:
            return json.loads(text[brace_start: brace_end + 1])
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Cannot extract valid JSON from LLM response: {text[:300]}")


def _validate_fragment(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and normalize a parsed fragment dict."""
    title = str(data.get("title", "")).strip() or "Untitled"
    summary = str(data.get("summary", "")).strip()
    tags = [str(t).strip().lower() for t in data.get("tags", []) if t][:5]
    concepts = [str(c).strip() for c in data.get("concepts", []) if c][:8]
    key_points = [str(p).strip() for p in data.get("key_points", []) if p][:5]
    source_type = str(data.get("source_type", "note")).strip()
    language = str(data.get("language", "en")).strip()

    return {
        "title": title,
        "summary": summary,
        "tags": tags,
        "concepts": concepts,
        "key_points": key_points,
        "source_type": source_type,
        "language": language,
    }


def parse(
    text: str,
    llm: LLMProvider,
    *,
    language: str = "zh",
    source: Optional[str] = None,
    extra_meta: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Parse raw text into a structured knowledge fragment using LLM.

    Args:
        text: Raw input text
        llm: LLM provider instance
        language: Output language ('zh' or 'en')
        source: Original source (URL or file path) for metadata
        extra_meta: Additional metadata to merge into the fragment

    Returns:
        Fragment dict ready for WikiDB.add()
    """
    messages = _build_parse_prompt(text, language)
    response = llm.complete(messages)
    raw = _extract_json(response)
    fragment = _validate_fragment(raw)

    # Add raw content and source metadata
    fragment["content"] = text[:5000]  # Store first 5000 chars of source
    if source:
        fragment["source"] = source
    if extra_meta:
        fragment.update(extra_meta)

    return fragment


def parse_batch(
    texts: List[str],
    llm: LLMProvider,
    *,
    language: str = "zh",
    sources: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """
    Parse multiple texts sequentially.
    Returns list of fragment dicts (skipping any that fail).
    """
    results = []
    for i, text in enumerate(texts):
        source = sources[i] if sources and i < len(sources) else None
        try:
            frag = parse(text, llm, language=language, source=source)
            results.append(frag)
        except Exception as e:
            print(f"  [warning] Failed to parse item {i+1}: {e}")
    return results
