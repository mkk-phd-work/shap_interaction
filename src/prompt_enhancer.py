"""
Prompt Enhancer - Transforms vague user input into clear, structured prompts.

This module provides utilities to improve and clarify user requests by:
- Analyzing intent and identifying ambiguities
- Extracting relevant context
- Suggesting appropriate tools
- Structuring output for better downstream processing
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Tuple
from enum import Enum
import json
import re


class ComplexityLevel(Enum):
    """Complexity classification for user input."""
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"


class Domain(Enum):
    """Domain classification for tasks."""
    TECHNICAL = "technical"
    CREATIVE = "creative"
    ANALYTICAL = "analytical"
    ADMINISTRATIVE = "administrative"
    OTHER = "other"


@dataclass
class IntentAnalysis:
    """Analysis of user intent."""
    primary_goal: str
    sub_tasks: List[str] = field(default_factory=list)
    complexity: ComplexityLevel = ComplexityLevel.MODERATE
    domain: Domain = Domain.TECHNICAL
    keywords: List[str] = field(default_factory=list)


@dataclass
class Ambiguity:
    """Identified ambiguity in user input."""
    aspect: str
    description: str
    question: str
    severity: str = "important"  # critical, important, minor


@dataclass
class Context:
    """Extracted context from input."""
    constraints: List[str] = field(default_factory=list)
    existing_knowledge: List[str] = field(default_factory=list)
    expected_output_type: str = "text"
    stakeholders: List[str] = field(default_factory=list)


@dataclass
class EnhancedPrompt:
    """Enhanced, structured prompt output."""
    original: str
    refined: str
    intent: str
    primary_goal: str
    sub_goals: List[str] = field(default_factory=list)
    constraints: List[str] = field(default_factory=list)
    suggested_tools: List[str] = field(default_factory=list)
    clarifications: Dict[str, str] = field(default_factory=dict)
    confidence: float = 0.8
    complexity: str = "moderate"
    domain: str = "technical"

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)

    def format_detailed(self) -> str:
        """Format as detailed structured prompt."""
        output = f"""
## Enhanced Prompt

### Original Request
{self.original}

### Primary Goal
{self.primary_goal}

### Sub-Goals
{chr(10).join(f'- {goal}' for goal in self.sub_goals)}

### Expected Output
{self.expected_output_type if hasattr(self, 'expected_output_type') else 'Structured response'}

### Constraints & Requirements
{chr(10).join(f'- {constraint}' for constraint in self.constraints) if self.constraints else '- No specific constraints'}

### Suggested Tools/Approaches
{chr(10).join(f'- {tool}' for tool in self.suggested_tools) if self.suggested_tools else '- None specified'}

### Clarifications
{chr(10).join(f'**{k}**: {v}' for k, v in self.clarifications.items()) if self.clarifications else '- No clarifications needed'}

### Refined Prompt
{self.refined}

### Confidence Level
{self.confidence * 100:.0f}%
"""
        return output.strip()

    def format_concise(self) -> str:
        """Format as concise bullet-point prompt."""
        output = f"""Goal: {self.primary_goal}

Tasks:
{chr(10).join(f'• {goal}' for goal in self.sub_goals)}

Tools: {', '.join(self.suggested_tools) if self.suggested_tools else 'None'}

Constraints: {', '.join(self.constraints) if self.constraints else 'None'}

Confidence: {self.confidence * 100:.0f}%
"""
        return output.strip()


class PromptEnhancer:
    """
    Enhances and clarifies user prompts for better AI processing.
    
    Usage:
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("Can you help with the code?")
        print(enhanced.format_detailed())
    """

    # Keywords for domain detection
    TECHNICAL_KEYWORDS = {
        'code', 'debug', 'implement', 'refactor', 'api', 'database',
        'performance', 'error', 'function', 'class', 'module', 'test',
        'deployment', 'docker', 'kubernetes', 'python', 'javascript'
    }

    CREATIVE_KEYWORDS = {
        'design', 'create', 'write', 'story', 'concept', 'idea',
        'brainstorm', 'ideate', 'artistic', 'visual', 'content'
    }

    ANALYTICAL_KEYWORDS = {
        'analyze', 'understand', 'explain', 'investigate', 'research',
        'evaluate', 'assess', 'review', 'compare', 'metrics', 'data'
    }

    # Ambiguity patterns
    VAGUE_PATTERNS = {
        r'\bhow\b': "Clarify: What specific aspect?",
        r'\bhelp\b': "Clarify: What type of assistance needed?",
        r'\bfix\b': "Clarify: What specifically needs fixing?",
        r'\bimprove\b': "Clarify: Improve what aspect?",
        r'\boptimize\b': "Clarify: Optimize for what metric?",
    }

    COMPLEXITY_INDICATORS = {
        'simple': ['simple', 'quick', 'basic', 'easy', 'straightforward'],
        'complex': ['complex', 'intricate', 'sophisticated', 'multi-step', 'advanced']
    }

    def __init__(self):
        """Initialize the prompt enhancer."""
        self.analysis_history: List[IntentAnalysis] = []

    def enhance(self, user_input: str, auto_clarify: bool = False) -> EnhancedPrompt:
        """
        Main enhancement method.
        
        Args:
            user_input: Raw user input to enhance
            auto_clarify: Whether to auto-fill clarifications
            
        Returns:
            EnhancedPrompt with refined version
        """
        # Analyze the input
        intent = self.analyze_intent(user_input)
        self.analysis_history.append(intent)

        # Identify issues
        ambiguities = self.identify_ambiguities(user_input)
        context = self.extract_context(user_input)

        # Generate suggestions
        tools = self.suggest_tools(intent.primary_goal)
        refined = self._generate_refined_prompt(intent, context)

        # Build clarifications
        clarifications = {}
        if auto_clarify:
            clarifications = self._auto_clarify(ambiguities)

        # Calculate confidence
        confidence = self._calculate_confidence(ambiguities, clarifications)

        return EnhancedPrompt(
            original=user_input,
            refined=refined,
            intent=intent.primary_goal,
            primary_goal=intent.primary_goal,
            sub_goals=intent.sub_tasks,
            constraints=context.constraints,
            suggested_tools=tools,
            clarifications=clarifications,
            confidence=confidence,
            complexity=intent.complexity.value,
            domain=intent.domain.value
        )

    def analyze_intent(self, text: str) -> IntentAnalysis:
        """
        Analyze user intent from text.
        
        Args:
            text: User input text
            
        Returns:
            IntentAnalysis with identified goals
        """
        text_lower = text.lower()

        # Detect domain
        domain = self._detect_domain(text_lower)

        # Extract primary goal
        primary_goal = self._extract_primary_goal(text)

        # Identify sub-tasks
        sub_tasks = self._identify_sub_tasks(text)

        # Assess complexity
        complexity = self._assess_complexity(text_lower)

        # Extract keywords
        keywords = self._extract_keywords(text_lower)

        return IntentAnalysis(
            primary_goal=primary_goal,
            sub_tasks=sub_tasks,
            complexity=complexity,
            domain=domain,
            keywords=keywords
        )

    def identify_ambiguities(self, text: str) -> List[Ambiguity]:
        """
        Identify ambiguities in user input.
        
        Args:
            text: User input text
            
        Returns:
            List of identified ambiguities
        """
        ambiguities: List[Ambiguity] = []

        # Check for vague language
        for pattern, message in self.VAGUE_PATTERNS.items():
            if re.search(pattern, text.lower()):
                ambiguities.append(Ambiguity(
                    aspect="Vague wording",
                    description=f"Found: '{pattern}'",
                    question=message,
                    severity="important"
                ))

        # Check for missing specifics
        if len(text.split()) < 10:
            ambiguities.append(Ambiguity(
                aspect="Brief input",
                description="Input is very short and may lack context",
                question="Can you provide more details about your goal?",
                severity="important"
            ))

        # Check for multiple possible interpretations
        if ' or ' in text.lower() or ' either ' in text.lower():
            ambiguities.append(Ambiguity(
                aspect="Alternative options",
                description="Multiple possible interpretations detected",
                question="Which option is your primary goal?",
                severity="important"
            ))

        return ambiguities

    def extract_context(self, text: str) -> Context:
        """
        Extract context information from input.
        
        Args:
            text: User input text
            
        Returns:
            Context with extracted information
        """
        context = Context()

        # Extract constraints (look for "must", "should", "don't", etc.)
        constraint_keywords = ['must', 'should not', 'avoid', 'limited', 'constrain']
        for keyword in constraint_keywords:
            if keyword in text.lower():
                # Find sentences with constraints
                sentences = text.split('.')
                for sentence in sentences:
                    if keyword in sentence.lower():
                        context.constraints.append(sentence.strip())

        # Extract output expectations
        if 'output' in text.lower() or 'result' in text.lower() or 'provide' in text.lower():
            context.expected_output_type = "structured"
        if 'list' in text.lower() or 'table' in text.lower():
            context.expected_output_type = "list/table"
        if 'code' in text.lower():
            context.expected_output_type = "code"

        return context

    def suggest_tools(self, goal: str) -> List[str]:
        """
        Suggest relevant tools for the task.
        
        Args:
            goal: Primary goal/task
            
        Returns:
            List of suggested tool names
        """
        suggestions = []
        goal_lower = goal.lower()

        # Map goals to tools
        tool_mappings = {
            'analyze': ['semantic_search', 'grep_search'],
            'understand': ['read_file', 'semantic_search'],
            'implement': ['read_file', 'create_file', 'replace_string_in_file'],
            'debug': ['grep_search', 'get_errors'],
            'test': ['run_notebook_cell', 'get_errors'],
            'search': ['semantic_search', 'grep_search', 'github-search'],
            'fetch': ['fetch_webpage', 'read_file'],
            'document': ['create_file', 'read_file'],
        }

        # Find matching tools
        for keyword, tools in tool_mappings.items():
            if keyword in goal_lower:
                suggestions.extend(tools)

        # Remove duplicates while preserving order
        seen = set()
        unique_suggestions = []
        for tool in suggestions:
            if tool not in seen:
                seen.add(tool)
                unique_suggestions.append(tool)

        return unique_suggestions[:5]  # Return top 5 suggestions

    def _detect_domain(self, text_lower: str) -> Domain:
        """Detect domain from text keywords."""
        tech_score = sum(1 for kw in self.TECHNICAL_KEYWORDS if kw in text_lower)
        creative_score = sum(1 for kw in self.CREATIVE_KEYWORDS if kw in text_lower)
        analytical_score = sum(1 for kw in self.ANALYTICAL_KEYWORDS if kw in text_lower)

        scores = {
            Domain.TECHNICAL: tech_score,
            Domain.CREATIVE: creative_score,
            Domain.ANALYTICAL: analytical_score
        }

        return max(scores, key=scores.get) if max(scores.values()) > 0 else Domain.OTHER

    def _extract_primary_goal(self, text: str) -> str:
        """Extract primary goal from text."""
        # Remove common filler phrases
        cleaned = re.sub(r'(can you|could you|please|help|what|how|why|when|where)', '', text, flags=re.IGNORECASE)
        cleaned = cleaned.strip().rstrip('?')
        return cleaned[:100] if cleaned else text[:50]

    def _identify_sub_tasks(self, text: str) -> List[str]:
        """Identify sub-tasks from text."""
        sub_tasks = []

        # Look for numbered or bulleted items
        numbered = re.findall(r'\d+\.\s+(.+?)(?=\d+\.|$)', text)
        if numbered:
            sub_tasks.extend(numbered)

        # Look for conjunctions that might indicate sub-tasks
        if ' and ' in text.lower():
            parts = text.lower().split(' and ')
            if len(parts) <= 3:
                sub_tasks.extend([p.strip() for p in parts])

        return sub_tasks[:5] if sub_tasks else ["Complete the requested task"]

    def _assess_complexity(self, text_lower: str) -> ComplexityLevel:
        """Assess task complexity."""
        simple_indicators = self.COMPLEXITY_INDICATORS['simple']
        complex_indicators = self.COMPLEXITY_INDICATORS['complex']

        simple_score = sum(1 for indicator in simple_indicators if indicator in text_lower)
        complex_score = sum(1 for indicator in complex_indicators if indicator in text_lower)

        if complex_score > simple_score:
            return ComplexityLevel.COMPLEX
        elif simple_score > complex_score:
            return ComplexityLevel.SIMPLE

        # Count words as another factor
        word_count = len(text_lower.split())
        if word_count > 50:
            return ComplexityLevel.COMPLEX
        elif word_count < 15:
            return ComplexityLevel.SIMPLE

        return ComplexityLevel.MODERATE

    def _extract_keywords(self, text_lower: str) -> List[str]:
        """Extract key technical keywords from text."""
        all_keywords = (
            self.TECHNICAL_KEYWORDS |
            self.CREATIVE_KEYWORDS |
            self.ANALYTICAL_KEYWORDS
        )
        return [kw for kw in all_keywords if kw in text_lower]

    def _generate_refined_prompt(self, intent: IntentAnalysis, context: Context) -> str:
        """Generate refined prompt from analysis."""
        lines = [
            f"Goal: {intent.primary_goal}",
            "",
            "Tasks:",
        ]

        for i, task in enumerate(intent.sub_tasks, 1):
            lines.append(f"  {i}. {task}")

        if context.constraints:
            lines.append("")
            lines.append("Constraints:")
            for constraint in context.constraints[:3]:
                lines.append(f"  • {constraint}")

        lines.append("")
        lines.append("Expected Output Type: " + context.expected_output_type)

        return "\n".join(lines)

    def _auto_clarify(self, ambiguities: List[Ambiguity]) -> Dict[str, str]:
        """Auto-generate clarifications for ambiguities."""
        clarifications = {}
        for ambiguity in ambiguities:
            clarifications[ambiguity.aspect] = ambiguity.question
        return clarifications

    def _calculate_confidence(self, ambiguities: List[Ambiguity], clarifications: Dict[str, str]) -> float:
        """Calculate confidence score."""
        base_confidence = 1.0

        # Reduce for critical ambiguities without clarification
        for ambiguity in ambiguities:
            if ambiguity.severity == "critical" and ambiguity.aspect not in clarifications:
                base_confidence -= 0.2
            elif ambiguity.severity == "important" and ambiguity.aspect not in clarifications:
                base_confidence -= 0.1

        return max(0.3, min(1.0, base_confidence))

    def batch_enhance(self, inputs: List[str]) -> List[EnhancedPrompt]:
        """
        Enhance multiple prompts.
        
        Args:
            inputs: List of user inputs
            
        Returns:
            List of enhanced prompts
        """
        return [self.enhance(text) for text in inputs]

    def export_analysis(self, enhanced: EnhancedPrompt, format: str = 'json') -> str:
        """
        Export enhanced prompt in various formats.
        
        Args:
            enhanced: Enhanced prompt to export
            format: 'json', 'markdown', or 'detailed'
            
        Returns:
            Formatted string
        """
        if format == 'json':
            return json.dumps(enhanced.to_dict(), indent=2)
        elif format == 'markdown':
            return enhanced.format_detailed()
        elif format == 'concise':
            return enhanced.format_concise()
        else:
            return str(enhanced)


# Convenience functions for quick usage
def enhance_prompt(user_input: str) -> EnhancedPrompt:
    """Quick enhancement without instantiating class."""
    enhancer = PromptEnhancer()
    return enhancer.enhance(user_input, auto_clarify=True)


def format_enhanced(user_input: str, format: str = 'detailed') -> str:
    """Quick enhancement and formatting."""
    enhancer = PromptEnhancer()
    enhanced = enhancer.enhance(user_input, auto_clarify=True)
    if format == 'detailed':
        return enhanced.format_detailed()
    elif format == 'concise':
        return enhanced.format_concise()
    else:
        return enhanced.export_analysis(enhanced, format)
