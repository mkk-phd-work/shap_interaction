# VS Code Custom Agents - Workflow Guide

## Complete Development Workflow

Your custom agents work together in a coordinated workflow. Here's how to use them:

```
┌─────────────────┐
│   Prompt        │
│   Enhancer      │ User input: vague/incomplete request
└────────┬────────┘
         │ Clarify & Structure
         ▼
    ┌─────────────┐
    │  Designer   │ Architecture & technology decisions
    └────┬────────┘
         │
    ┌─────────────┐
    │   Planner   │ Create detailed plan with test cases
    └────┬────────┘
         │
    ┌────┴────────────────────────────────────────┐
    │                                             │
    ▼                                             ▼
┌──────────────┐                        ┌──────────────┐
│ Test Writer  │                        │Implementation│
│(TDD Approach)│                        │   Agent      │
└──────┬───────┘                        └───────┬──────┘
       │ Failing Tests                          │ Code
       │ (RED 🔴)                                │
       │                                        │
       └────────────────┬─────────────────────┘
                        │
                        ▼
                ┌──────────────────┐
                │  Code Review     │ Check quality & security
                │  Agent           │
                └────────┬─────────┘
                         │
                    ┌────┴─────┐
                    │           │
              Issues Found   Approved ✓
                    │           │
                    ▼           ▼
              [Back to Fix]  Ready to Merge
```

## Step-by-Step Workflow

### 1. START: Vague Request
```
User: "Help with the code"
```

### 2. ENHANCEMENT AGENT
Clarify and structure the request

**Agent**: Prompt Enhancer
**Input**: Vague/unclear request
**Output**: 
```
## Enhanced Request
Goal: Analyze and improve code quality
Tasks:
  - Identify issues
  - Suggest improvements
  - Provide examples
Constraints: Maintain compatibility
```

**Decision**: Ready to design? → Use **Designer** next

---

### 3. DESIGN AGENT
Make architecture and technology decisions

**Agent**: Designer
**Input**: Refined goal from Enhancement
**Output**:
```
# System Design

## Technology Stack Decision
Language: Python
Framework: FastAPI
Database: PostgreSQL
Architecture: REST API

## System Architecture
[Component diagram]
[Data flow]

## Cross-Cutting Concerns
- Security: JWT authentication
- Caching: Redis for performance
- Logging: Structured JSON logs
- Error handling: Graceful degradation
```

**Decision**: Design complete? → Use **Planner** next

---

### 4. PLANNING AGENT
Create detailed implementation plan

**Agent**: Planner
**Input**: Design from Designer
**Output**:
```
# Implementation Plan

## Architecture Design
[From Designer]

## Implementation Phases
Phase 1: Setup
Phase 2: Core functionality
Phase 3: Edge cases
Phase 4: Testing
Phase 5: Documentation

## Test Plan
[Unit tests, integration tests, edge cases]

## Success Criteria
[Measurable outcomes]
```

**Decision Point**:
- Option A: Write tests first (TDD) → Use **Test Writer**
- Option B: Implement directly → Use **Implementation**

---

### 4A. TEST WRITER AGENT (Test-First Approach)
Write failing tests before implementation

**Agent**: Test Writer
**Input**: Implementation plan
**Output**:
```python
# test_feature.py

def test_feature_happy_path():
    """Test normal operation"""
    assert my_function(input) == expected

def test_feature_edge_case():
    """Test edge case"""
    assert my_function(empty_input) raises ValueError

def test_feature_error_handling():
    """Test error scenario"""
    with pytest.raises(ConnectionError):
        my_function()
```

**Tests Status**: 🔴 RED (Failing - as expected)

**Next**: Implement code to pass these tests → Use **Implementation**

---

### 4B. IMPLEMENTATION AGENT
Write code following the plan

**Agent**: Implementation
**Input**: Implementation plan (or failing tests)
**Output**:
```python
# feature.py

def my_function(input_data):
    """
    Implement the feature.
    
    Args:
        input_data: Input parameter
        
    Returns:
        Processed result
        
    Raises:
        ValueError: If input invalid
    """
    if not input_data:
        raise ValueError("Input required")
    
    # Implementation
    result = process(input_data)
    return result
```

**Implementation Status**: ✓ Complete
**Tests Status**: 🟢 GREEN (Passing - if using TDD)

**Next**: Get code reviewed → Use **Code Review**

---

### 5. CODE REVIEW AGENT
Review for quality, security, performance

**Agent**: Code Review
**Input**: Implemented code
**Output**:
```
# Code Review: Feature X

## Summary
Status: APPROVED ✓
Quality: Good
Security: No issues
Performance: Acceptable

## Issues Found
None

## Strengths
✓ Clear error handling
✓ Good test coverage
✓ Well documented
```

**Decision Point**:
- Issues found? → Fix them → Resubmit for review
- Approved? → Ready to merge! ✓

---

## Different Workflow Paths

### Path 1: TDD (Test-First) - RECOMMENDED
```
Enhancement → Designer → Planning → Test Writer → Implementation → Code Review → Merge
```

**Benefits:**
- Clear architecture upfront
- Clear requirements via tests
- Easier review (tests show intent)
- Better code design
- Fewer bugs
- Technology decisions made early

### Path 2: Traditional (Code-First)
```
Enhancement → Designer → Planning → Implementation → Code Review → Merge
```

**When to use:**
- Quick prototypes
- Proof of concepts
- Familiar patterns
- Simple features

### Path 3: Complex Feature
```
Enhancement → Designer → Planning 
    ├→ Test Writer (define requirements)
    ├→ Implementation (build component A)
    ├→ Code Review (verify A)
    ├→ Implementation (build component B)
    ├→ Code Review (verify B)
    └→ Integration testing
```

---

## Handoff Buttons

Each agent has handoff buttons to move to the next agent:

### From Prompt Enhancer
- **Create Implementation Plan** → Planner
- **Write Failing Tests First** → Test Writer

### From Planner
- **Start Implementation** → Implementation
- **Write Failing Tests First** → Test Writer
- **Back to Enhancement** → Prompt Enhancer

### From Test Writer
- **Implement to Pass Tests** → Implementation
- **Review Tests** → Code Review
- **Back to Planning** → Planner

### From Implementation
- **Review for Quality & Security** → Code Review
- **Back to Planning** → Planner
- **Write Tests** → Test Writer

### From Code Review
- **Fix Issues & Re-review** → Implementation
- **Back to Planning** → Planner
- **Approve & Merge** → Complete ✓

---

## When to Use Each Agent

### Prompt Enhancer
- ✓ Vague or unclear requirement
- ✓ Need to structure a complex task
- ✓ Preparing work for handoff
- ✓ Want to clarify thinking

### Planner
- ✓ After enhancement (always)
- ✓ Need detailed strategy
- ✓ Planning team collaboration
- ✓ Estimating effort

### Test Writer
- ✓ Define requirements via tests
- ✓ TDD approach (recommended)
- ✓ Complex features
- ✓ Critical/security code

### Implementation
- ✓ Ready to code
- ✓ Have clear requirements
- ✓ Following a plan
- ✓ Writing production code

### Code Review
- ✓ After implementation (always)
- ✓ Before merge
- ✓ Security-sensitive code
- ✓ Performance-critical code

---

## Example: Full Workflow

### 1. User Input
```
"Build a user authentication system with OAuth2"
```

### 2. Enhancement Agent
```
Goal: Implement OAuth2 user authentication system

Tasks:
  1. Design OAuth2 flow
  2. Implement token generation
  3. Add user session management
  4. Implement refresh tokens
  
Output: Working OAuth2 system with tests
Constraints: Backward compatible, must pass security audit
```

### 3. Planning Agent
```
# Implementation Plan: OAuth2 Authentication

## Architecture
- OAuth2 provider integration
- Token manager service
- Session middleware
- User model updates

## Phases
1. Setup: Install dependencies, create base structure
2. Core: OAuth2 flow, token generation
3. Edge Cases: Error handling, timeout scenarios
4. Testing: All edge cases covered (80% coverage)
5. Docs: API documentation, integration guide

## Test Cases
- Happy path: User logs in with OAuth2
- Edge case: Token expiration
- Error: Invalid credentials
- Security: CSRF protection
```

### 4. Test Writer
```python
# tests/test_oauth2.py

def test_oauth2_login_success():
    """User successfully logs in"""
    assert login_oauth2(valid_code) == {"token": "...", "user": {...}}

def test_oauth2_token_refresh():
    """Token refresh works"""
    assert refresh_token(refresh_token) == {"token": "..."}

def test_oauth2_invalid_code():
    """Invalid code raises error"""
    with pytest.raises(OAuthError):
        login_oauth2("invalid_code")

def test_oauth2_csrf_protection():
    """CSRF state parameter validated"""
    assert validate_oauth_state(request) is True
```

**Status**: 🔴 All failing (as expected)

### 5. Implementation Agent
```python
# auth/oauth2.py

def login_oauth2(code: str) -> dict:
    """
    Authenticate user via OAuth2.
    
    Args:
        code: Authorization code from OAuth provider
        
    Returns:
        Token and user info
        
    Raises:
        OAuthError: If code invalid
    """
    if not code:
        raise OAuthError("Code required")
    
    token_data = exchange_code_for_token(code)
    user = get_user_from_token(token_data)
    
    return {
        "token": token_data["access_token"],
        "user": user.to_dict()
    }

# ... more implementations
```

**Status**: 🟢 All tests passing!

### 6. Code Review Agent
```
# Code Review: OAuth2 Implementation

Status: APPROVED ✓

✓ Clear error handling
✓ Security tokens not logged
✓ Input validation present
✓ CSRF protection implemented
✓ Test coverage: 82%
✓ Documentation complete
✓ No security vulnerabilities

Ready to merge!
```

### 7. Merge & Deploy ✓

---

## Tips & Best Practices

### For Best Results

1. **Start with Enhancement**
   - Never skip this step
   - Clarifies requirements early
   - Saves time later

2. **Always Plan**
   - Even for simple tasks
   - Identifies edge cases
   - Prevents rework

3. **Use TDD for Critical Code**
   - Security-sensitive code
   - Complex logic
   - High-value features

4. **Review Everything**
   - Before merge always
   - Catches bugs early
   - Improves code quality

5. **Iterate if Needed**
   - Code review finds issues?
   - Go back to implementation
   - Fix and re-review
   - This is normal!

### Keyboard Shortcuts

- Open Chat: `Ctrl+L` (or `Cmd+L` on Mac)
- Switch Agents: Type `/` and select from dropdown
- Copy chat response: Hover and click copy icon
- Pin important message: Hover and click pin icon

---

## Common Scenarios

### Scenario 1: Quick Fix
```
Start: "Add error handling to login"
→ Enhancement (quick clarification)
→ Implementation (straightforward)
→ Code Review (verify)
→ Merge ✓
```

### Scenario 2: Complex Feature
```
Start: "Build payment system"
→ Enhancement (clarify all requirements)
→ Planning (detailed design)
→ Test Writer (define test cases)
→ Implementation (build with tests)
→ Code Review (quality check)
→ Merge ✓
```

### Scenario 3: Security-Critical
```
Start: "Implement authentication"
→ Enhancement (must be thorough)
→ Planning (architecture review)
→ Test Writer (security tests)
→ Implementation (build secure)
→ Code Review (security focus)
→ Merge ✓
```

---

## Getting Help

- Check agent descriptions for details
- Each agent has examples
- Follow the handoff buttons
- Read the anti-patterns (what NOT to do)
- Use tools like `#tool:search` for context

---

## Summary

**The Workflow:**
1. **Enhance** vague requests into clear specs
2. **Plan** detailed approach with tests
3. **Test** or **Implement** based on approach
4. **Review** code for quality & security
5. **Merge** when approved ✓

**Key Principle:**
Better planning and testing early = Fewer problems later!

Use the workflow that fits your needs. Most teams benefit from the TDD approach for important code.
