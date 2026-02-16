# Prompt Enhancer - Usage Guide

## Quick Start

### Basic Usage

```python
from src.prompt_enhancer import enhance_prompt, format_enhanced

# Quick enhancement
enhanced = enhance_prompt("Help with the code")
print(enhanced.format_detailed())

# Or get formatted output directly
formatted = format_enhanced("Fix the bug", format='detailed')
print(formatted)
```

### Output

```
## Enhanced Prompt

### Original Request
Help with the code

### Primary Goal
Help with the code

### Clarifications
**Brief input**: Can you provide more details about your goal?
**Vague wording**: Clarify: What type of assistance needed?

### Refined Prompt
Goal: Help with the code

Tasks:
  1. Complete the requested task

### Confidence Level
80%
```

---

## Integration with VS Code Custom Agents

The Prompt Enhancer is designed as a custom agent that can be used in your VS Code workflow. Use it in your `.agent.md` files:

```markdown
---
name: My Specialized Agent
description: Complete a specific task
tools: ['search', 'fetch', 'read_file']
---

# Before proceeding with this task:

Use #tool:semantic_search to understand the codebase, then reference
the output from this custom prompt enhancer agent to clarify ambiguities.
```

---

## Core Features

### 1. Intent Analysis

Automatically detects what the user is trying to accomplish:

```python
enhancer = PromptEnhancer()
intent = enhancer.analyze_intent("Debug the authentication error")

print(intent.primary_goal)  # "Debug the authentication error"
print(intent.domain)        # Domain.TECHNICAL
print(intent.complexity)    # ComplexityLevel.MODERATE
print(intent.keywords)      # ['debug', 'error', 'authentication']
```

**Domains Detected:**
- `TECHNICAL`: Code, debugging, implementation
- `CREATIVE`: Writing, design, brainstorming
- `ANALYTICAL`: Data analysis, evaluation, research
- `ADMINISTRATIVE`: Setup, configuration
- `OTHER`: Unclassified

**Complexity Levels:**
- `SIMPLE`: Straightforward tasks (e.g., "list files")
- `MODERATE`: Standard tasks with context
- `COMPLEX`: Multi-step or sophisticated tasks

### 2. Ambiguity Detection

Identifies unclear aspects that need clarification:

```python
enhancer = PromptEnhancer()
ambiguities = enhancer.identify_ambiguities("Can you help me with this?")

for amb in ambiguities:
    print(f"Aspect: {amb.aspect}")
    print(f"Question: {amb.question}")
    print(f"Severity: {amb.severity}")
    # Output:
    # Aspect: Vague wording
    # Question: Clarify: What type of assistance needed?
    # Severity: important
```

**Ambiguity Types:**
- Vague language ("help", "improve", "fix")
- Brief input (< 10 words)
- Multiple interpretations ("or", "either")

### 3. Context Extraction

Identifies constraints and output expectations:

```python
context = enhancer.extract_context(
    "Create a REST API. Must maintain backward compatibility."
)

print(context.constraints)
# Output: ['Must maintain backward compatibility.']

print(context.expected_output_type)
# Output: 'code'
```

### 4. Tool Suggestions

Recommends appropriate tools for the task:

```python
tools = enhancer.suggest_tools("Analyze the codebase")
# Output: ['semantic_search', 'grep_search']

tools = enhancer.suggest_tools("Implement new feature")
# Output: ['read_file', 'create_file', 'replace_string_in_file']
```

### 5. Confidence Scoring

Provides confidence level (0-1) indicating clarity:

```python
clear_input = enhancer.enhance(
    "Implement OAuth2 authentication with unit tests"
)
print(clear_input.confidence)  # ~0.9

vague_input = enhancer.enhance("Fix it")
print(vague_input.confidence)  # ~0.6
```

---

## Advanced Usage

### Batch Processing

Enhance multiple prompts at once:

```python
enhancer = PromptEnhancer()
prompts = [
    "Optimize database queries",
    "Add error handling",
    "Write tests",
]

results = enhancer.batch_enhance(prompts)
for result in results:
    print(f"{result.original}: {result.confidence:.0%}")
```

### Custom Output Formats

```python
enhanced = enhancer.enhance("Create a new feature")

# Detailed format with all information
print(enhanced.format_detailed())

# Concise bullet-point format
print(enhanced.format_concise())

# JSON export for programmatic use
print(enhancer.export_analysis(enhanced, format='json'))

# Convert to dictionary
data = enhanced.to_dict()
```

### Auto-Clarification

Automatically generate clarifications for ambiguities:

```python
enhanced = enhancer.enhance(
    "Help with the code",
    auto_clarify=True  # Enable auto-clarification
)

print(enhanced.clarifications)
# {
#     'Brief input': 'Can you provide more details about your goal?',
#     'Vague wording': 'Clarify: What type of assistance needed?'
# }
```

### Accessing Analysis History

```python
enhancer = PromptEnhancer()
enhancer.enhance("Task 1")
enhancer.enhance("Task 2")
enhancer.enhance("Task 3")

print(len(enhancer.analysis_history))  # 3
print(enhancer.analysis_history[0].primary_goal)  # "Task 1"
```

---

## Data Structures

### EnhancedPrompt

```python
@dataclass
class EnhancedPrompt:
    original: str                    # Original user input
    refined: str                     # Structured, improved prompt
    intent: str                      # Primary intent extracted
    primary_goal: str                # Main goal to accomplish
    sub_goals: List[str]             # Sub-tasks identified
    constraints: List[str]           # Requirements and constraints
    suggested_tools: List[str]       # Recommended tools
    clarifications: Dict[str, str]   # Ambiguity clarifications
    confidence: float                # 0-1 confidence score
    complexity: str                  # 'simple', 'moderate', 'complex'
    domain: str                      # Task domain
```

### IntentAnalysis

```python
@dataclass
class IntentAnalysis:
    primary_goal: str               # Extracted goal
    sub_tasks: List[str]            # Identified sub-tasks
    complexity: ComplexityLevel     # Task complexity
    domain: Domain                  # Task domain
    keywords: List[str]             # Identified keywords
```

---

## Real-World Examples

### Example 1: Vague Code Review Request

**Input:**
```
"Can you check my code for bugs?"
```

**Enhanced Output:**
```
## Enhanced Prompt

### Original Request
Can you check my code for bugs?

### Primary Goal
Check code for bugs

### Clarifications
**Vague wording**: Clarify: What specific aspect?
**Brief input**: Can you provide more details about your goal?

### Suggested Tools
- semantic_search
- grep_search
- get_errors

### Refined Prompt
Goal: Check code for bugs

Tasks:
  1. Identify potential bugs
  2. Suggest fixes
  3. Provide test cases

### Confidence Level
75%
```

### Example 2: Detailed Feature Request

**Input:**
```
Add OAuth2 authentication to the API. Must maintain backward 
compatibility. Include tests and documentation.
```

**Enhanced Output:**
```
## Enhanced Prompt

### Original Request
Add OAuth2 authentication to the API. Must maintain backward compatibility...

### Primary Goal
Add OAuth2 authentication

### Sub-Goals
- Implement OAuth2 flow
- Maintain backward compatibility
- Create tests
- Document changes

### Constraints
- Must maintain backward compatibility
- Must include security best practices

### Suggested Tools
- read_file
- create_file
- replace_string_in_file

### Confidence Level
95%
```

---

## Integration Examples

### With Semantic Search

```python
from src.prompt_enhancer import enhance_prompt

user_input = "Help improve performance"
enhanced = enhance_prompt(user_input)

# Now use suggested tools
for tool in enhanced.suggested_tools:
    print(f"Use #tool:{tool} to {enhanced.primary_goal}")
```

### With Custom Agents

```markdown
---
name: Code Analyzer
description: Analyze and explain code
tools: ['semantic_search', 'read_file']
---

# Instructions

1. First, enhance the user's request using the prompt enhancer
2. Identify the primary goal from the enhanced prompt
3. Use the suggested tools to analyze the code
4. Provide detailed analysis based on the refined prompt
```

### With Batch Processing

```python
from src.prompt_enhancer import PromptEnhancer

enhancer = PromptEnhancer()
user_queries = [
    "Fix the bug",
    "Optimize queries",
    "Add tests",
    "Document API",
]

enhanced_queries = enhancer.batch_enhance(user_queries)

for i, eq in enumerate(enhanced_queries, 1):
    print(f"{i}. {eq.primary_goal}")
    print(f"   Confidence: {eq.confidence:.0%}")
    print(f"   Tools: {', '.join(eq.suggested_tools)}")
```

---

## Testing

### Running Tests

```bash
# Run all tests
python -m pytest tests/test_prompt_enhancer.py -v

# Run specific test class
python -m pytest tests/test_prompt_enhancer.py::TestIntentAnalysis -v

# Run with coverage
python -m pytest tests/test_prompt_enhancer.py --cov=src.prompt_enhancer
```

### Running Validation

```bash
python scripts/validate_prompt_enhancer.py
```

---

## Configuration & Customization

### Adjust Keyword Detection

Edit the keyword lists in `PromptEnhancer` class:

```python
class PromptEnhancer:
    TECHNICAL_KEYWORDS = {
        'code', 'debug', 'implement', ...
    }
    
    CREATIVE_KEYWORDS = {
        'design', 'create', 'write', ...
    }
```

### Adjust Complexity Indicators

```python
COMPLEXITY_INDICATORS = {
    'simple': ['simple', 'quick', 'basic'],
    'complex': ['complex', 'advanced', 'multi-step']
}
```

### Adjust Tool Mappings

```python
tool_mappings = {
    'analyze': ['semantic_search', 'grep_search'],
    'implement': ['read_file', 'create_file'],
    # Add more mappings
}
```

---

## Best Practices

1. **Use with Auto-Clarify for Vague Input**
   ```python
   enhanced = enhancer.enhance("Help", auto_clarify=True)
   ```

2. **Check Confidence Score**
   ```python
   if enhanced.confidence < 0.7:
       print("Please provide more details")
   ```

3. **Leverage Suggested Tools**
   ```python
   for tool in enhanced.suggested_tools:
       # Use the tool in your workflow
   ```

4. **Use Format That Fits Your Context**
   - `format_detailed()` for documentation
   - `format_concise()` for quick reference
   - `export_analysis(..., format='json')` for programmatic use

5. **Batch Process Similar Tasks**
   ```python
   related_tasks = ["Task A", "Task B", "Task C"]
   results = enhancer.batch_enhance(related_tasks)
   ```

---

## Troubleshooting

### Low Confidence Score

**Problem**: Enhanced prompt has low confidence
**Solution**: Provide more specific details in your input

```python
# ❌ Low confidence
enhance_prompt("Help")

# ✅ Better
enhance_prompt("Help debug the authentication error in login.py")
```

### Missing Tool Suggestions

**Problem**: No tools suggested
**Solution**: Ensure your goal contains action words

```python
# ❌ No suggestions
enhance_prompt("database thing")

# ✅ Better
enhance_prompt("Optimize database queries for performance")
```

### Ambiguities Not Detected

**Problem**: Auto-clarify not catching all ambiguities
**Solution**: Use vague language triggers; add manual review

```python
enhanced = enhancer.enhance(user_input, auto_clarify=True)
if enhanced.confidence < 0.8:
    # Request clarification manually
```

---

## API Reference

See [PROMPT_ENHANCER_DESIGN.md](PROMPT_ENHANCER_DESIGN.md) for detailed API documentation.

---

## Contributing

To extend the Prompt Enhancer:

1. Add new keyword groups to domain detection
2. Add ambiguity patterns to `VAGUE_PATTERNS`
3. Extend tool mappings in `suggest_tools()`
4. Add tests for new functionality
5. Update this guide

---

## License

This module is part of the shap_interaction project.
