# Prompt Enhancer - Quick Reference

## One-Liner Usage

```python
from src.prompt_enhancer import enhance_prompt
enhanced = enhance_prompt("Your request here")
print(enhanced.format_detailed())
```

## Key Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `enhance()` | Main enhancement | `EnhancedPrompt` |
| `analyze_intent()` | Extract goal | `IntentAnalysis` |
| `identify_ambiguities()` | Find unclear parts | `List[Ambiguity]` |
| `extract_context()` | Get constraints | `Context` |
| `suggest_tools()` | Recommend tools | `List[str]` |
| `batch_enhance()` | Process multiple | `List[EnhancedPrompt]` |
| `format_detailed()` | Verbose output | `str` |
| `format_concise()` | Brief output | `str` |

## Convenience Functions

```python
# Quick enhancement
from src.prompt_enhancer import enhance_prompt
enhanced = enhance_prompt("my request")

# Quick formatting
from src.prompt_enhancer import format_enhanced
output = format_enhanced("my request", format='detailed')
```

## EnhancedPrompt Fields

```python
enhanced.original          # Original user input (str)
enhanced.refined           # Structured prompt (str)
enhanced.intent            # Primary intent (str)
enhanced.primary_goal      # Main goal (str)
enhanced.sub_goals         # Sub-tasks (List[str])
enhanced.constraints       # Requirements (List[str])
enhanced.suggested_tools   # Tools to use (List[str])
enhanced.clarifications    # Need clarifications (Dict)
enhanced.confidence        # 0.0-1.0 score (float)
enhanced.complexity        # simple/moderate/complex (str)
enhanced.domain            # technical/creative/etc (str)
```

## Supported Domains

- `technical` - Code, debugging, implementation
- `creative` - Writing, design, brainstorming
- `analytical` - Data analysis, evaluation
- `administrative` - Setup, configuration
- `other` - Unclassified

## Complexity Levels

- `simple` - Quick, basic tasks
- `moderate` - Standard tasks with context
- `complex` - Advanced, multi-step tasks

## Output Formats

```python
enhanced.format_detailed()  # Full structured output
enhanced.format_concise()   # Bullet-point format
enhanced.to_dict()          # Dictionary format
enhancer.export_analysis(enhanced, format='json')  # JSON
```

## Common Patterns

### Check if clarification needed
```python
if enhanced.confidence < 0.7:
    print("Need more info")
```

### Get suggested tools
```python
for tool in enhanced.suggested_tools:
    print(f"Use {tool}")
```

### Process batch
```python
enhancer = PromptEnhancer()
results = enhancer.batch_enhance(["task1", "task2"])
```

### Auto-clarify ambiguities
```python
enhanced = enhancer.enhance(user_input, auto_clarify=True)
```

## Domain Detection Keywords

**Technical**: code, debug, implement, api, database, test, deploy, python, javascript

**Creative**: design, create, write, story, concept, brainstorm, artistic

**Analytical**: analyze, understand, evaluate, research, metrics, data

**Administrative**: setup, configure, environment, install, manage

## Ambiguity Detectors

- Vague words: "help", "improve", "fix", "optimize", "how"
- Brief input: less than 10 words
- Multiple options: "or", "either", "or maybe"

## Tool Mappings

- **Analyze** → `semantic_search`, `grep_search`
- **Understand** → `read_file`, `semantic_search`
- **Implement** → `read_file`, `create_file`, `replace_string_in_file`
- **Debug** → `grep_search`, `get_errors`
- **Test** → `run_notebook_cell`, `get_errors`
- **Search** → `semantic_search`, `grep_search`, `github-search`
- **Fetch** → `fetch_webpage`, `read_file`
- **Document** → `create_file`, `read_file`

## Running Tests

```bash
# All tests
python -m pytest tests/test_prompt_enhancer.py -v

# Specific class
python -m pytest tests/test_prompt_enhancer.py::TestIntentAnalysis -v

# With coverage
python -m pytest tests/test_prompt_enhancer.py --cov=src.prompt_enhancer
```

## Running Validation

```bash
python scripts/validate_prompt_enhancer.py
```

## Integration with Custom Agents

In your `.agent.md` file:

```markdown
---
name: My Agent
tools: ['semantic_search', 'read_file']
---

# Analyze the request using prompt enhancer concepts:
- Identify primary goal
- Find ambiguities
- Extract constraints
- Suggest tools
- Provide structured prompt
```

## Tips & Tricks

✓ Use `auto_clarify=True` for vague input
✓ Check `confidence` score to judge clarity
✓ Use `suggested_tools` for workflow guidance
✓ Batch process similar tasks together
✓ Use `format_concise()` for quick reference
✓ Use `format_detailed()` for documentation
✓ Check `sub_goals` to understand scope

## Common Use Cases

### Code Review
```python
enhance_prompt("Review my code for bugs and optimizations")
```

### Feature Implementation
```python
enhance_prompt("Add OAuth2 auth. Must be backward compatible. Include tests.")
```

### Data Analysis
```python
enhance_prompt("Analyze Q4 sales data. Find trends and anomalies.")
```

### Debugging
```python
enhance_prompt("Fix the authentication error in login.py")
```

### Documentation
```python
enhance_prompt("Document the API endpoints with examples")
```

## File Locations

- **Main Module**: `src/prompt_enhancer.py`
- **Tests**: `tests/test_prompt_enhancer.py`
- **Validation**: `scripts/validate_prompt_enhancer.py`
- **Design Doc**: `docs/PROMPT_ENHANCER_DESIGN.md`
- **Usage Guide**: `docs/PROMPT_ENHANCER_USAGE.md`
- **Custom Agent**: `.github/agents/prompt_enhancer.md`

## Example Output

```
## Enhanced Prompt

### Original Request
Help me with the code

### Primary Goal
Provide assistance with code

### Sub-Goals
- Identify the issue
- Suggest solution
- Provide examples

### Constraints & Requirements
- No specific constraints

### Suggested Tools/Approaches
- semantic_search
- read_file

### Clarifications
**Brief input**: Can you provide more details about your goal?

### Confidence Level
80%
```
