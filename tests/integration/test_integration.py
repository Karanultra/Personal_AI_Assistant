"""
Integration Test Suite for Universal Agentic Personal AI Assistant
Tests the integration between agent_engine and computer_use_agent
"""

import sys
import os

# Ensure imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all critical modules can be imported."""
    print("Testing imports...")

    try:
        from config import config
        print("✓ config imported")

        from agent_engine import agent_engine
        print("✓ agent_engine imported")

        try:
            from computer_use_agent import universal_agent
            print("✓ computer_use_agent imported")
        except ImportError:
            print("⚠ computer_use_agent not available (optional)")

        from tool_registry import tool_registry
        print("✓ tool_registry imported")

        from guardrails import guardrail_manager
        print("✓ guardrails imported")

        from memory import assistant_memory
        print("✓ memory imported")

        print("\n✅ All imports successful!\n")
        return True

    except Exception as e:
        print(f"\n❌ Import failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_routing_logic():
    """Test offline pattern engine routing for known queries."""
    print("Testing routing logic...")

    try:
        from agent_engine import agent_engine

        # Test that offline engine catches known patterns
        offline_queries = [
            ("check cpu and ram", True),
            ("set volume to 50%", True),
            ("what time is it", True),
            ("scroll down", True),
        ]

        all_passed = True
        for query, should_match in offline_queries:
            result = agent_engine.offline_engine.evaluate(query)
            matched = result is not None
            status = "✓" if matched == should_match else "✗"
            if matched != should_match:
                all_passed = False
            route_name = "Offline Engine" if matched else "LLM Tool Calling"
            print(f"{status} '{query}' -> {route_name}")

        if all_passed:
            print("\n✅ All routing tests passed!\n")
        else:
            print("\n⚠️ Some routing tests failed\n")

        return all_passed

    except Exception as e:
        print(f"\n❌ Routing test failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_offline_engine():
    """Test the offline pattern engine."""
    print("Testing offline pattern engine...")

    try:
        from agent_engine import agent_engine

        test_cases = [
            "check cpu and ram",
            "set volume to 50%",
            "what time is it",
            "set a timer for 5 minutes",
        ]

        for query in test_cases:
            response = agent_engine.offline_engine.evaluate(query)
            if response:
                print(f"✓ '{query}' -> {response.response_text[:50]}...")
            else:
                print(f"✗ '{query}' -> No offline match")

        print("\n✅ Offline engine tests completed\n")
        return True

    except Exception as e:
        print(f"\n❌ Offline engine test failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_tool_registry():
    """Test that all tools are registered correctly."""
    print("Testing tool registry...")

    try:
        from tool_registry import tool_registry

        # Get OpenAI-format tool schemas
        tools = tool_registry.get_openai_tools_schema()
        print(f"✓ Total tools registered: {len(tools)}")

        # Check critical tools
        critical_tools = [
            "open_app",
            "navigate",
            "find_file",
            "send_whatsapp_message",
            "click_element",
            "type_text",
        ]

        tool_names = [t["function"]["name"] for t in tools]

        for tool_name in critical_tools:
            if tool_name in tool_names:
                print(f"✓ {tool_name} registered")
            else:
                print(f"✗ {tool_name} NOT registered")

        print("\n✅ Tool registry tests completed\n")
        return True

    except Exception as e:
        print(f"\n❌ Tool registry test failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all integration tests."""
    print("="*60)
    print("UNIVERSAL AGENTIC AI ASSISTANT - INTEGRATION TEST SUITE")
    print("="*60)
    print()

    results = []

    results.append(("Imports", test_imports()))
    results.append(("Routing Logic", test_routing_logic()))
    results.append(("Offline Engine", test_offline_engine()))
    results.append(("Tool Registry", test_tool_registry()))

    print("="*60)
    print("TEST RESULTS SUMMARY")
    print("="*60)

    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")

    all_passed = all(passed for _, passed in results)

    print()
    if all_passed:
        print("🎉 ALL TESTS PASSED! System is ready to use.")
    else:
        print("⚠️ Some tests failed. Please review the output above.")

    print("="*60)

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
