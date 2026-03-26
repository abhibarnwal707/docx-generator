from app.schemas.common import RetrievalResult


class PromptService:
    def build_generation_prompt(self, user_prompt: str, retrieval_result: RetrievalResult) -> str:
        return f"""
You are generating a professional report from retrieved evidence.

User request:
{user_prompt}

Retrieved context:
{retrieval_result.context or "No relevant context was found."}

Rules:
- Use only the evidence in the retrieved context.
- Do not hallucinate metrics, figures, or facts not present in the context.
- If evidence is weak, stay conservative.
- Include tables or charts only if supported by evidence.
- Return JSON only.
- Follow this exact schema:
{{
  "title": "string",
  "sections": [
    {{
      "heading": "string",
      "content": "string",
      "bullets": ["string", "string"]
    }}
  ],
  "tables": [
    {{
      "title": "string",
      "headers": ["col1", "col2"],
      "rows": [["val1", "val2"]]
    }}
  ],
  "charts": [
    {{
      "type": "bar",
      "title": "string",
      "x_label": "string",
      "y_label": "string",
      "x": ["Jan", "Feb"],
      "y": [10, 20]
    }}
  ]
}}
""".strip()
