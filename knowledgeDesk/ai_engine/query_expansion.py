
import re

from ai_engine.llm import get_gemini_client


def expand_query(question):

    original_query = question.strip()

    if not original_query:
        return []

    prompt = f"""
You are a search query expansion assistant for an internal company
document search system.

Your task is to generate exactly 2 alternative search queries
for the user's question.

RULES:

1. Preserve the original meaning and intent.
2. Use different wording and relevant synonyms.
3. Expand contractions where appropriate.
   Example: "what's" should also be expressed as "what is".
4. Use natural language that could appear in company documents.
5. Do not answer the question.
6. Do not introduce unrelated topics.
7. Return only the 2 alternative queries, one per line.
8. Do not include numbering or explanations.

Original question:
{original_query}
"""

    try:

        client = get_gemini_client()

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        response_text = response.text or ""

        expanded_queries = []

        for line in response_text.splitlines():

            line = re.sub(
                r"^\s*(?:[-*]|\d+[.)])\s*",
                "",
                line
            )

            line = line.strip().strip('"').strip("'")

            if not line:
                continue

            if line.lower() == original_query.lower():
                continue

            if line not in expanded_queries:
                expanded_queries.append(line)

            if len(expanded_queries) == 2:
                break

        queries = [original_query]

        for expanded_query in expanded_queries:

            if expanded_query.lower() not in [
                query.lower() for query in queries
            ]:
                queries.append(expanded_query)

        print(f"Original query: {original_query}")
        print(f"Expanded queries: {queries[1:]}")

        return queries

    except Exception as error:

        print(f"Query expansion failed: {error}")
        print("Falling back to original query.")

        return [original_query]
