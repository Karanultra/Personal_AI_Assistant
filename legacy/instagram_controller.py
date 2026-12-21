"""
Instagram Controller Compatibility Adapter
==========================================
Thin backward-compatibility adapter that delegates directly to the single
universal computer-use agent (UniversalComputerUseAgent in computer_use_agent.py).
Contains ZERO application-specific planning or execution intelligence.
"""

from __future__ import annotations

# Import and re-export the Universal Computer-Use Agent and core data structures
from computer_use_agent import (
    ActionExecutionStatus,
    ComputerPrimitiveType,
    UIElement,
    UISnapshot,
    SnapshotDelta,
    SnapshotDeltaComputer,
    ComputerActionStep,
    ActionExecutionReport,
    ConversationContext,
    ComputerUsePrimitives,
    UniversalPerceptionEngine,
    ConsequenceSafetyGate,
    ModelReasoningPlanner,
    ClosedLoopExecutionEngine,
    UniversalComputerUseAgent,
    universal_agent
)

# Backward-compatible aliases
InstagramComputerUseAgent = UniversalComputerUseAgent
instagram_controller = universal_agent
ScreenPerceptionEngine = UniversalPerceptionEngine
DynamicComputerUsePlanner = ModelReasoningPlanner
PerceptionActionVerificationLoop = ClosedLoopExecutionEngine
GoalAndContextReasoner = ConsequenceSafetyGate
