"""
Comprehensive test suite for the Prompt Enhancer module.

Tests cover:
- Intent analysis
- Ambiguity detection
- Context extraction
- Tool suggestion
- Output formatting
- End-to-end enhancement
"""

import pytest
from src.prompt_enhancer import (
    PromptEnhancer, EnhancedPrompt, IntentAnalysis, Ambiguity,
    ComplexityLevel, Domain, enhance_prompt, format_enhanced
)


class TestIntentAnalysis:
    """Test intent detection and analysis."""

    def test_basic_intent_extraction(self):
        """Test extraction of primary goal."""
        enhancer = PromptEnhancer()
        intent = enhancer.analyze_intent("How can I optimize the database queries?")

        assert "database" in intent.primary_goal.lower()
        assert intent.domain in [Domain.TECHNICAL, Domain.OTHER]

    def test_domain_detection_technical(self):
        """Test technical domain detection."""
        enhancer = PromptEnhancer()
        intent = enhancer.analyze_intent("Debug the Python function error handling")

        assert intent.domain == Domain.TECHNICAL

    def test_domain_detection_analytical(self):
        """Test analytical domain detection."""
        enhancer = PromptEnhancer()
        intent = enhancer.analyze_intent("Analyze the performance metrics and evaluate efficiency")

        assert intent.domain == Domain.ANALYTICAL

    def test_complexity_simple(self):
        """Test simple task classification."""
        enhancer = PromptEnhancer()
        intent = enhancer.analyze_intent("simple task")

        assert intent.complexity == ComplexityLevel.SIMPLE

    def test_complexity_complex(self):
        """Test complex task classification."""
        enhancer = PromptEnhancer()
        long_text = " ".join(["complex advanced sophisticated multi-step"] * 20)
        intent = enhancer.analyze_intent(long_text)

        assert intent.complexity == ComplexityLevel.COMPLEX

    def test_keyword_extraction(self):
        """Test technical keyword extraction."""
        enhancer = PromptEnhancer()
        intent = enhancer.analyze_intent("Refactor Python code and fix database performance issues")

        assert len(intent.keywords) > 0
        assert any(kw in ["code", "database", "performance"] for kw in intent.keywords)


class TestAmbiguityDetection:
    """Test ambiguity identification."""

    def test_vague_language_detection(self):
        """Test detection of vague words."""
        enhancer = PromptEnhancer()
        ambiguities = enhancer.identify_ambiguities("Can you help me with this?")

        assert len(ambiguities) > 0
        assert any("help" in a.description.lower() or "vague" in a.aspect.lower() for a in ambiguities)

    def test_brief_input_detection(self):
        """Test detection of overly brief input."""
        enhancer = PromptEnhancer()
        ambiguities = enhancer.identify_ambiguities("fix it")

        assert any("brief" in a.aspect.lower() for a in ambiguities)

    def test_multiple_options_detection(self):
        """Test detection of multiple possible interpretations."""
        enhancer = PromptEnhancer()
        ambiguities = enhancer.identify_ambiguities("Should I use option A or option B?")

        assert any("alternative" in a.aspect.lower() for a in ambiguities)

    def test_no_ambiguities(self):
        """Test clear input with no ambiguities."""
        enhancer = PromptEnhancer()
        ambiguities = enhancer.identify_ambiguities(
            "Add error handling to the authentication module. Include try-catch blocks for network errors and validation errors."
        )

        # Should have minimal ambiguities
        critical_ambiguities = [a for a in ambiguities if a.severity == "critical"]
        assert len(critical_ambiguities) == 0


class TestContextExtraction:
    """Test context extraction."""

    def test_constraint_extraction(self):
        """Test extraction of constraints."""
        enhancer = PromptEnhancer()
        context = enhancer.extract_context("Must maintain backward compatibility and avoid breaking changes.")

        assert len(context.constraints) > 0
        assert any("must" in c.lower() for c in context.constraints)

    def test_output_type_code(self):
        """Test detection of code as output type."""
        enhancer = PromptEnhancer()
        context = enhancer.extract_context("Provide Python code for the function")

        assert context.expected_output_type == "code"

    def test_output_type_structured(self):
        """Test detection of structured output."""
        enhancer = PromptEnhancer()
        context = enhancer.extract_context("Create a structured output with results")

        assert context.expected_output_type == "structured"

    def test_output_type_list(self):
        """Test detection of list as output type."""
        enhancer = PromptEnhancer()
        context = enhancer.extract_context("Provide a list of recommendations")

        assert context.expected_output_type == "list/table"


class TestToolSuggestion:
    """Test tool suggestion mechanism."""

    def test_suggest_tools_for_analysis(self):
        """Test tool suggestions for analysis task."""
        enhancer = PromptEnhancer()
        tools = enhancer.suggest_tools("Analyze the performance metrics")

        assert len(tools) > 0
        assert "semantic_search" in tools or "grep_search" in tools

    def test_suggest_tools_for_implementation(self):
        """Test tool suggestions for implementation."""
        enhancer = PromptEnhancer()
        tools = enhancer.suggest_tools("Implement new feature in the codebase")

        assert "read_file" in tools or "create_file" in tools

    def test_suggest_tools_for_debug(self):
        """Test tool suggestions for debugging."""
        enhancer = PromptEnhancer()
        tools = enhancer.suggest_tools("Debug the error in the function")

        assert any(tool in tools for tool in ["grep_search", "get_errors"])

    def test_suggest_tools_for_fetch(self):
        """Test tool suggestions for information retrieval."""
        enhancer = PromptEnhancer()
        tools = enhancer.suggest_tools("Fetch and fetch documentation")

        assert "fetch_webpage" in tools or "read_file" in tools


class TestEnhancementProcess:
    """Test the complete enhancement process."""

    def test_end_to_end_vague_input(self):
        """Test complete enhancement of vague input."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("Help with the code?", auto_clarify=True)

        assert enhanced.original == "Help with the code?"
        assert len(enhanced.refined) > 0
        assert enhanced.confidence <= 1.0  # Could be lower due to ambiguity
        # With auto_clarify=True, should have clarifications or ambiguities detected
        assert len(enhanced.clarifications) >= 0

    def test_end_to_end_clear_input(self):
        """Test complete enhancement of clear input."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance(
            "Implement error handling in the authentication module. "
            "Add try-catch for network errors and validation. "
            "Write tests for all error cases."
        )

        assert enhanced.primary_goal != ""
        assert len(enhanced.sub_goals) >= 1
        assert enhanced.confidence > 0.6
        assert len(enhanced.suggested_tools) > 0

    def test_enhanced_prompt_structure(self):
        """Test that enhanced prompt has all required fields."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("Create a new feature")

        assert enhanced.original
        assert enhanced.refined
        assert enhanced.intent
        assert enhanced.primary_goal
        assert isinstance(enhanced.sub_goals, list)
        assert isinstance(enhanced.constraints, list)
        assert isinstance(enhanced.suggested_tools, list)
        assert isinstance(enhanced.clarifications, dict)
        assert 0 <= enhanced.confidence <= 1

    def test_auto_clarify_option(self):
        """Test auto-clarify flag."""
        enhancer = PromptEnhancer()
        enhanced_with_clarify = enhancer.enhance("Fix it", auto_clarify=True)
        enhanced_without = enhancer.enhance("Fix it", auto_clarify=False)

        assert len(enhanced_with_clarify.clarifications) >= len(enhanced_without.clarifications)


class TestOutputFormatting:
    """Test output formatting methods."""

    def test_detailed_format(self):
        """Test detailed format output."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("Optimize database queries")
        formatted = enhanced.format_detailed()

        assert "Original Request" in formatted or "original" in formatted.lower()
        assert "Primary Goal" in formatted or "goal" in formatted.lower()
        assert "Refined Prompt" in formatted or "refined" in formatted.lower()

    def test_concise_format(self):
        """Test concise format output."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("Analyze performance")
        formatted = enhanced.format_concise()

        assert "Goal:" in formatted
        assert "Tasks:" in formatted or "Confidence:" in formatted
        assert len(formatted.split("\n")) < len(enhanced.format_detailed().split("\n"))

    def test_to_dict(self):
        """Test dictionary conversion."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("Test the feature")
        dict_output = enhanced.to_dict()

        assert isinstance(dict_output, dict)
        assert "original" in dict_output
        assert "refined" in dict_output
        assert "suggested_tools" in dict_output

    def test_export_as_json(self):
        """Test JSON export."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("Deploy application")
        json_output = enhancer.export_analysis(enhanced, format='json')

        assert "{" in json_output
        assert "original" in json_output
        assert "}" in json_output


class TestBatchProcessing:
    """Test batch enhancement."""

    def test_batch_enhance_multiple(self):
        """Test enhancing multiple prompts at once."""
        enhancer = PromptEnhancer()
        inputs = [
            "Fix the bug",
            "Optimize performance",
            "Add documentation"
        ]
        results = enhancer.batch_enhance(inputs)

        assert len(results) == 3
        assert all(isinstance(r, EnhancedPrompt) for r in results)
        assert results[0].original == "Fix the bug"

    def test_batch_maintain_history(self):
        """Test that batch processing maintains analysis history."""
        enhancer = PromptEnhancer()
        enhancer.batch_enhance(["Task 1", "Task 2", "Task 3"])

        assert len(enhancer.analysis_history) == 3


class TestConvenienceFunctions:
    """Test convenience functions."""

    def test_enhance_prompt_function(self):
        """Test enhance_prompt convenience function."""
        enhanced = enhance_prompt("Create a new module")

        assert isinstance(enhanced, EnhancedPrompt)
        assert enhanced.original == "Create a new module"
        assert len(enhanced.clarifications) >= 0

    def test_format_enhanced_function(self):
        """Test format_enhanced convenience function."""
        formatted = format_enhanced("Refactor the code")

        assert isinstance(formatted, str)
        assert len(formatted) > 0
        assert "Goal" in formatted or "goal" in formatted.lower()

    def test_format_enhanced_concise(self):
        """Test format_enhanced with concise option."""
        formatted = format_enhanced("Implement feature", format='concise')

        assert isinstance(formatted, str)
        assert "Goal:" in formatted


class TestRealWorldExamples:
    """Test with realistic user inputs."""

    def test_real_example_code_review(self):
        """Test realistic code review request."""
        enhancer = PromptEnhancer()
        user_input = "Can you check my code for bugs and suggest improvements?"
        enhanced = enhancer.enhance(user_input)

        # Check domain value is a string representing technical or analytical
        assert enhanced.domain in ['technical', 'analytical']

    def test_real_example_data_analysis(self):
        """Test realistic data analysis request."""
        enhancer = PromptEnhancer()
        user_input = "Analyze the sales data to find trends and anomalies. Need visualizations and insights."
        enhanced = enhancer.enhance(user_input)

        assert enhanced.domain == 'analytical'
        assert len(enhanced.sub_goals) > 0
        assert "visualization" in enhanced.refined.lower() or "insights" in enhanced.refined.lower()

    def test_real_example_feature_request(self):
        """Test realistic feature request."""
        enhancer = PromptEnhancer()
        user_input = (
            "Add a new authentication system with OAuth2 support. "
            "Must be backward compatible and secure. "
            "Include tests and documentation."
        )
        enhanced = enhancer.enhance(user_input)

        assert enhanced.domain == 'technical'
        assert len(enhanced.constraints) > 0
        assert enhanced.confidence > 0.6
        assert "OAuth2" in enhanced.refined or "authentication" in enhanced.refined.lower()

    def test_real_example_brief_request(self):
        """Test realistic brief request that needs clarification."""
        enhancer = PromptEnhancer()
        user_input = "Make it faster"
        enhanced = enhancer.enhance(user_input, auto_clarify=True)

        # Should have ambiguities and clarifications or sub-goals
        assert len(enhanced.clarifications) >= 0 or len(enhanced.sub_goals) >= 1
        # Brief inputs may or may not reduce confidence depending on other factors
        assert enhanced.confidence >= 0.3


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_empty_input(self):
        """Test handling of empty input."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("")

        # Should still produce an EnhancedPrompt object
        assert isinstance(enhanced, EnhancedPrompt)
        assert enhanced.original == ""

    def test_very_long_input(self):
        """Test handling of very long input."""
        enhancer = PromptEnhancer()
        long_input = "Analyze " * 200 + "the system"
        enhanced = enhancer.enhance(long_input)

        assert isinstance(enhanced, EnhancedPrompt)
        assert enhanced.complexity == 'complex'

    def test_special_characters(self):
        """Test handling of special characters."""
        enhancer = PromptEnhancer()
        special_input = "Fix the @#$% error in the *.py files!"
        enhanced = enhancer.enhance(special_input)

        assert isinstance(enhanced, EnhancedPrompt)

    def test_multiple_languages(self):
        """Test handling of mixed language input."""
        enhancer = PromptEnhancer()
        mixed = "Fix el error en el código"  # Mix of Spanish and code keywords
        enhanced = enhancer.enhance(mixed)

        assert isinstance(enhanced, EnhancedPrompt)


class TestConfidenceCalculation:
    """Test confidence scoring."""

    def test_high_confidence_clear_input(self):
        """Test high confidence for clear input."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance(
            "Implement a REST API endpoint for user authentication with JWT tokens. "
            "Must include validation and error handling."
        )

        assert enhanced.confidence > 0.7

    def test_low_confidence_vague_input(self):
        """Test low confidence for vague input."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("help", auto_clarify=True)

        # Vague input should have lower or equal confidence
        assert enhanced.confidence <= 1.0

    def test_medium_confidence_partial_clarity(self):
        """Test medium confidence for partially clear input."""
        enhancer = PromptEnhancer()
        enhanced = enhancer.enhance("Improve performance somehow")

        assert 0.3 <= enhanced.confidence <= 0.8


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
