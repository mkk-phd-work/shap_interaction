# VS Code Custom Agents - Complete Setup

## What You Have

A complete set of **6 interconnected VS Code custom agents** that work together to guide you through the entire software development workflow:

### 1. **Prompt Enhancer** 
- Clarifies vague/incomplete user requests
- Structures tasks into actionable prompts
- Identifies missing information
- Hands off to Designer

### 2. **Designer**
- Creates system architecture and technical design
- Makes technology stack decisions
- Designs data models and system components
- Addresses security, performance, and deployment
- Hands off to Planner

### 3. **Planner**
- Creates detailed implementation plans
- Defines test strategy upfront
- Lists all phases and tasks
- Sets success criteria
- Hands off to Implementation or Test Writer

### 4. **Test Writer**
- Writes failing tests first (TDD approach)
- Defines requirements via test cases
- Covers all scenarios (happy path, edge cases, errors)
- Hands off to Implementation

### 5. **Implementation**
- Writes production-ready code
- Follows the plan and passes tests
- Implements with best practices
- Includes error handling and documentation
- Hands off to Code Review

### 6. **Code Review**
- Reviews code for quality
- Checks security and performance
- Validates test coverage
- Approves or requests fixes
- Final gate before merge

## Recommended Workflows

### 🏆 **BEST: Test-Driven Development (TDD)**
```
Enhancement → Planning → Test Writer → Implementation → Code Review → Merge
```
**Benefits**: Clear requirements, fewer bugs, better design, easy review

### ⚡ **QUICK: Traditional Flow**
```
Enhancement → Planning → Implementation → Code Review → Merge
```
**When**: Simple features, quick prototypes, familiar patterns

### 🔒 **SECURE: Security-Critical**
```
Enhancement → Planning → Test Writer (security focus) → Implementation → Code Review (security) → Merge
```
**When**: Authentication, payments, data protection

## How to Use

### Getting Started
1. **Open Chat** in VS Code (`Ctrl+L`)
2. **Select Agent** from dropdown → Choose "Prompt Enhancer"
3. **Paste your request**: "Build X feature"
4. **Use handoff buttons** to move to next agent
5. **Repeat** until code is ready to merge

### Example Workflow

**Step 1**: Paste vague request
```
"Help me build a login system"
```

**Step 2**: Use Prompt Enhancer to clarify
```
Goal: Implement user authentication with email/password
Tasks: 1. User registration 2. Login 3. Password reset
Output: Working auth system with tests
```
*Click: "Create Implementation Plan"*

**Step 3**: Use Planner to detail the plan
```
Phase 1: Setup database and models
Phase 2: Implement registration
Phase 3: Implement login
Phase 4: Add password reset
Test plan: [All edge cases covered]
```
*Click: "Write Failing Tests First"*

**Step 4**: Use Test Writer to define tests
```python
def test_user_registration(): ...
def test_user_login(): ...
def test_password_reset(): ...
```
*Click: "Implement to Pass Tests"*

**Step 5**: Use Implementation to write code
```python
def register_user(email, password): ...
def login_user(email, password): ...
def reset_password(token): ...
```
*Click: "Review for Quality & Security"*

**Step 6**: Use Code Review to verify
```
Status: APPROVED ✓
- No security issues
- 82% test coverage
- Well documented
```
**Ready to merge!**

## File Structure

```
.github/agents/
├── prompt_enhancer.md      # Start here - clarify requests
├── planner.md              # Create detailed plans
├── test-writer.md          # Write tests first
├── implementation.md       # Write production code
├── code-review.md          # Review for quality
├── WORKFLOW_GUIDE.md       # This complete guide
└── (all linked with handoff buttons)
```

## Key Features

### ✅ Clarification
- Identifies ambiguous requirements
- Suggests improvements
- Fills in missing context
- Provides "what NOT to do" guidance

### ✅ Planning
- Breaks features into phases
- Defines test strategy
- Sets success criteria
- Identifies risks

### ✅ Test-First
- Writes requirements as tests
- Clear success definition
- Red → Green → Refactor cycle
- Tests = living documentation

### ✅ Quality Implementation
- Follows plan exactly
- Best practices included
- Error handling comprehensive
- Well documented

### ✅ Professional Review
- Quality checks
- Security review
- Performance analysis
- Coverage verification

## What Each Agent Asks

### Prompt Enhancer
> "Enter a task, question, or request to be clarified and enhanced"

### Planner
> "Paste a refined task to create a comprehensive implementation plan"

### Test Writer
> "Paste the implementation plan or code to write tests for"

### Implementation
> "Paste the implementation plan with specific tasks to code"

### Code Review
> "Paste the code to review or implementation summary"

## Handoff Buttons

Each agent provides buttons to move forward:

- **Planner**: "Start Implementation" or "Write Failing Tests First"
- **Test Writer**: "Implement to Pass Tests" or "Review Tests"
- **Implementation**: "Review for Quality & Security" or "Write Tests"
- **Code Review**: "Fix Issues & Re-review" or "Approve & Merge"

*Click to auto-switch agents with context preserved!*

## Tips for Success

### 1. Always Start with Enhancement
```
✓ Clarifies vague requirements
✓ Identifies missing information
✓ Prevents misunderstandings
✓ Saves time later
```

### 2. Create a Plan (Even for Small Tasks)
```
✓ Breaks down complexity
✓ Identifies edge cases
✓ Estimates effort
✓ Communicates approach
```

### 3. Use TDD for Important Code
```
✓ Tests define requirements
✓ Easier to review
✓ Fewer bugs
✓ Better design
```

### 4. Always Review Before Merge
```
✓ Catches bugs
✓ Improves code quality
✓ Shares knowledge
✓ Maintains standards
```

### 5. Iterate if Needed
```
✓ Code review finds issues?
✓ Click "Fix Issues & Re-review"
✓ Go back to implementation
✓ This is normal and expected!
```

## Common Patterns

### Pattern 1: Bug Fix
```
Enhancement (identify the bug) 
→ Implementation (fix it)
→ Code Review (verify fix)
```

### Pattern 2: New Feature
```
Enhancement (clarify requirements)
→ Planning (detail design)
→ Test Writer (define tests)
→ Implementation (build it)
→ Code Review (quality gate)
```

### Pattern 3: Refactoring
```
Enhancement (clarify scope)
→ Planning (architecture improvement)
→ Test Writer (verify existing behavior)
→ Implementation (refactor with tests)
→ Code Review (ensure no regressions)
```

## Tools Available to Agents

Each agent has access to powerful tools:

- **search**: Search for code and documentation
- **read_file**: Read existing code for context
- **create_file**: Create new files
- **replace_string_in_file**: Update existing files
- **fetch**: Fetch documentation and examples

This means agents can actually look at your codebase for context!

## Questions Answered

### "Which agent should I use first?"
**Always**: Prompt Enhancer (even if you think you're clear)

### "Can I skip planning?"
**No**: Plans prevent rework and identify issues early

### "Should I use TDD?"
**Yes**: For important/complex code. Simple tasks can skip it.

### "What if code review finds issues?"
**Normal**: Click "Fix Issues & Re-review" and fix them

### "Can I go back to an earlier agent?"
**Yes**: Each agent has handoff buttons to previous agents

### "Do agents read my actual code?"
**Yes**: They can search and read your files for context

## Getting Started Now

1. **Open VS Code Chat** (`Ctrl+L`)
2. **Click Agent Dropdown** at the top
3. **Select "Prompt Enhancer"**
4. **Paste your task** (vague is fine!)
5. **Let the workflow guide you** through handoff buttons

---

## Summary

You now have a **professional development workflow** built into VS Code:

| Agent | Purpose | Next |
|-------|---------|------|
| **Prompt Enhancer** | Clarify & structure | Planner |
| **Planner** | Create detailed plan | Test Writer or Implementation |
| **Test Writer** | Write failing tests | Implementation |
| **Implementation** | Write production code | Code Review |
| **Code Review** | Verify quality | Merge or Back to fix |

**Result**: Better code, fewer bugs, clearer thinking, professional quality.

Happy coding! 🚀
