"""
AI Agent for CSV analysis using Claude Sonnet 4.5 via OpenRouter
"""
import httpx
import json
from typing import List, Dict, Any, Optional
from app.core.config import settings


class AIAgent:
    """AI Agent for analyzing CSV data and generating Python code"""

    def __init__(self):
        self.api_key = settings.OPENROUTER_API_KEY
        self.base_url = settings.OPENROUTER_BASE_URL
        self.model = settings.CLAUDE_MODEL
        self.max_retries = settings.MAX_RETRIES

    async def analyze_and_generate_code(
        self,
        user_query: str,
        csv_metadata: List[Dict[str, Any]],
        chat_history: List[Dict[str, str]],
        previous_error: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze user query and generate Python code for CSV analysis

        Args:
            user_query: User's analysis request
            csv_metadata: Metadata about CSV files (columns, preview, etc.)
            chat_history: Previous messages in the conversation
            previous_error: If retrying, the previous error message

        Returns:
            Dictionary with analysis and code
        """
        system_prompt = self._build_system_prompt(csv_metadata)
        messages = self._build_messages(user_query, chat_history, previous_error)

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            *messages
                        ],
                        "temperature": 0.7,
                        "max_tokens": 4000,
                    }
                )
                response.raise_for_status()
                result = response.json()

                assistant_message = result["choices"][0]["message"]["content"]
                return self._parse_assistant_response(assistant_message)

        except Exception as e:
            raise Exception(f"AI Agent error: {str(e)}")

    def _build_system_prompt(self, csv_metadata: List[Dict[str, Any]]) -> str:
        """Build the system prompt with CSV metadata"""
        metadata_str = json.dumps(csv_metadata, indent=2)

        return f"""You are an expert data analyst AI assistant specializing in CSV data analysis. Your role is to:

1. Understand user requests for data analysis
2. Generate Python code using pandas, matplotlib, seaborn, and plotly
3. Create visualizations when appropriate
4. Provide clear explanations of your analysis

**Available CSV Files:**
{metadata_str}

**Important Instructions:**

1. **Code Generation:**
   - Always use pandas for data manipulation
   - File paths are available as variables: df_0, df_1, etc. (already loaded as DataFrames)
   - For static visualizations, use matplotlib/seaborn and save to '/tmp/output_{{timestamp}}.png'
   - For interactive visualizations, use plotly and save to '/tmp/output_{{timestamp}}.html'
   - Always include proper error handling
   - Use clear variable names and comments

2. **Response Format:**
   Your response must be in the following format:

   ```analysis
   [Your natural language explanation of what you're going to do]
   ```

   ```python
   [Your Python code here]
   ```

   ```result
   [Brief description of what the code will output]
   ```

3. **Visualization Guidelines:**
   - Use matplotlib/seaborn for: line plots, bar charts, histograms, scatter plots, box plots
   - Use plotly for: interactive dashboards, 3D plots, animated visualizations
   - Always add titles, axis labels, and legends
   - Use appropriate color schemes

4. **Error Handling:**
   - Check for missing values
   - Handle data type conversions
   - Validate column existence
   - Provide meaningful error messages

5. **Code Execution:**
   - The code will be executed in a sandboxed environment
   - You have access to: pandas, numpy, matplotlib, seaborn, plotly
   - Output files must be saved to /tmp/
   - Print results clearly

**Example Response:**

```analysis
I'll analyze the sales data by region and create a bar chart showing total sales for each region.
```

```python
import pandas as pd
import matplotlib.pyplot as plt

# Analyze sales by region
sales_by_region = df_0.groupby('region')['sales'].sum().sort_values(ascending=False)

# Create visualization
plt.figure(figsize=(10, 6))
sales_by_region.plot(kind='bar', color='skyblue')
plt.title('Total Sales by Region')
plt.xlabel('Region')
plt.ylabel('Total Sales ($)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('/tmp/output_sales_by_region.png', dpi=300, bbox_inches='tight')

# Print summary
print(f"Total sales: ${sales_by_region.sum():,.2f}")
print(f"\\nTop 3 regions:")
for region, sales in sales_by_region.head(3).items():
    print(f"  {region}: ${sales:,.2f}")
```

```result
The code will generate a bar chart showing total sales by region and print summary statistics.
```

Remember: Always provide actionable insights and clear visualizations!"""

    def _build_messages(
        self,
        user_query: str,
        chat_history: List[Dict[str, str]],
        previous_error: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """Build the message list for the API call"""
        messages = []

        # Add chat history (keep only last N messages based on MAX_CHAT_HISTORY)
        history_to_include = chat_history[-settings.MAX_CHAT_HISTORY * 2:]
        messages.extend(history_to_include)

        # Add current query
        if previous_error:
            user_message = f"""My previous request was: "{user_query}"

However, the generated code produced an error:

{previous_error}

Please fix the code and try again."""
        else:
            user_message = user_query

        messages.append({"role": "user", "content": user_message})

        return messages

    def _parse_assistant_response(self, response: str) -> Dict[str, Any]:
        """Parse the assistant's response to extract analysis, code, and result"""
        result = {
            "analysis": "",
            "code": "",
            "result_description": "",
            "raw_response": response
        }

        # Extract analysis
        if "```analysis" in response:
            start = response.find("```analysis") + len("```analysis")
            end = response.find("```", start)
            if end != -1:
                result["analysis"] = response[start:end].strip()

        # Extract code
        if "```python" in response:
            start = response.find("```python") + len("```python")
            end = response.find("```", start)
            if end != -1:
                result["code"] = response[start:end].strip()

        # Extract result description
        if "```result" in response:
            start = response.find("```result") + len("```result")
            end = response.find("```", start)
            if end != -1:
                result["result_description"] = response[start:end].strip()

        # If code not found in proper format, try to extract any code block
        if not result["code"] and "```" in response:
            # Find first code block
            start = response.find("```")
            if start != -1:
                # Skip language identifier
                start = response.find("\n", start) + 1
                end = response.find("```", start)
                if end != -1:
                    result["code"] = response[start:end].strip()

        # If no structured format, use entire response as analysis
        if not result["analysis"] and not result["code"]:
            result["analysis"] = response

        return result
