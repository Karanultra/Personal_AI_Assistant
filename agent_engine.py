"""
Intelligence Agent Engine for Universal Agentic Personal AI Assistant.
Coordinates multi-provider LLM function calling (Gemini, OpenAI, Ollama)
with a robust Offline Fallback Pattern-Matching Rule Engine for WhatsApp, Instagram, Chrome Search, YouTube, and System Tools.
"""

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from config import config
from platform_tools import ToolExecutionResult, platform_tools

# Safe Gemini SDK import
try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None

# Safe OpenAI SDK import
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


@dataclass
class AgentResponse:
    """Standardized response from the agent engine."""
    response_text: str
    spoken_text: str
    tool_calls: List[ToolExecutionResult] = field(default_factory=list)
    provider_used: str = "offline"
    is_offline_fallback: bool = False


class OfflinePatternEngine:
    """
    Intelligent pattern-matching rule engine for offline or zero-API-key execution.
    Recognizes explicit intent for YouTube, Instagram, WhatsApp, Chrome Search, and host platform automation.
    """

    GREETING_PATTERNS = [
        r"^(hi|hello|hey|greetings|good\s+(morning|afternoon|evening|day)|sup|howdy)\b",
        r"^(who\s+are\s+you|what\s+is\s+your\s+name|what\s+can\s+you\s+do|help)\b",
    ]

    # YouTube Playback & Search Patterns
    YOUTUBE_PLAY_PATTERNS = [
        # "open youtube and search Barbad and play the song" / "open yt and search Barbad and play the" / "open youtube and search Believer and play"
        r"^(?:open|launch|start)?\s*(?:youtube|yt)\s*(?:and\s+)?(?:search|find|lookup)\s+(?:for\s+)?(?P<query>.+?)\s+(?:and\s+)?(?:play|start|listen)(?:\s+(?:the\s+)?(?:song|video|track|music|it|the))?$",
        
        # "search Barbad on youtube and play it" / "search for Barbad and play on youtube"
        r"^(?:search|find|lookup)\s+(?:for\s+)?(?P<query>.+?)\s+(?:on|in|via)\s+(?:youtube|yt)\s+(?:and\s+)?(?:play|start|listen)(?:\s+(?:the\s+)?(?:song|video|track|it))?$",
        
        # "open youtube and play Barbad" / "open youtube and play the song Barbad"
        r"^(?:open\s+)?(?:youtube|yt)\s*(?:and\s+)?(?:play|listen\s+to|start|stream)\s+(?:the\s+)?(?:song|video|track|music)?\s*(?P<query>.+?)$",
        
        # "play Barbad on youtube" / "play the song Barbad on yt" / "play song Barbad"
        r"^play\s+(?:the\s+)?(?:song|video|music|track)?\s*(?!reels?\b|instagram\b|insta\b)(?P<query>.+?)(?:\s+(?:on|via|in)\s+(?:youtube|yt))?$",
        
        # "open youtube and search Barbad" / "open yt and search Barbad"
        r"^(?:open|launch|start)?\s*(?:youtube|yt)\s*(?:and\s+)?(?:search|find|lookup)\s+(?:for\s+)?(?P<query>.+)$",
        
        # "search youtube for Barbad" / "search Barbad on youtube"
        r"^(?:search|find|lookup)\s+(?:on\s+youtube\s+for|youtube\s+for)\s+(?P<query>.+)$",
        r"^(?:search|find|lookup)\s+(?:for\s+)?(?P<query>.+?)\s+(?:on|in)\s+(?:youtube|yt)$",
    ]

    # YouTube Playback Control Patterns (Pause, Stop, Resume, Forward, Rewind, Skip Ad, Speed, Captions, Settings, Theater, Fullscreen, Mute)
    YOUTUBE_CONTROL_PATTERNS = [
        # Skip ad (e.g. "skip the add", "skip ad", "skip ads", "skip advertisement")
        (r"^(?:skip|close|dismiss|bypass)\s+(?:the\s+)?(?:ad|ads|add|adds|advertisement|sponsor)$", "skip_ad"),
        
        # Play / Resume current song/video (e.g. "play the song", "play the video", "play video", "play song", "resume the song", "resume the video", "resume song", "resume video", "play", "resume", "unpause")
        (r"^(?:play|resume|unpause)\s+(?:the\s+)?(?:video|song|music|track|playback|youtube|yt|current\s+song|current\s+video)?$", "resume"),
        (r"^(?:play|resume|unpause)$", "resume"),

        # Pause / Stop current song/video (e.g. "pause the song", "pause the video", "pause song", "pause video", "stop the video", "stop the song", "stop song", "stop video", "stop", "pause", "stop playing")
        (r"^(?:pause|puase|pouse|pase|puse|paus|stop|sop|stopp)\s+(?:the\s+)?(?:video|song|music|track|playback|youtube|yt|playing|current\s+song|current\s+video)?$", "pause"),
        (r"^(?:pause|puase|pouse|stop|sop)$", "pause"),

        # Playback speed controls (e.g. "set playback speed to 1.5x", "set speed to 2x", "play faster", "slow down video")
        (r"^(?:set|change|put|adjust)?\s*(?:the\s+)?(?:playback\s+)?speed\s+(?:to\s+)?(?P<spd>\d+(?:\.\d+)?)\s*x?$", "set_speed"),
        (r"^(?:play|watch)\s+(?:at\s+)?(?P<spd>\d+(?:\.\d+)?)\s*x\s*(?:speed)?$", "set_speed"),
        (r"^(?:set|change|put)?\s*(?:the\s+)?(?:playback\s+)?speed\s+(?:to\s+)?(?P<spd>normal|default|1x?)$", "set_speed_normal"),
        (r"^(?:increase|raise|boost|speed\s+up|speedup)\s+(?:the\s+)?(?:video\s+|playback\s+)?speed$", "speed_up"),
        (r"^(?:play\s+)?faster(?:\s+speed)?$", "speed_up"),
        (r"^(?:speed\s+up)\s*(?:the\s+)?(?:video|playback)?$", "speed_up"),
        (r"^(?:decrease|lower|reduce|slow\s+down|slowdown)\s+(?:the\s+)?(?:video\s+|playback\s+)?speed$", "slow_down"),
        (r"^(?:play\s+)?slower(?:\s+speed)?$", "slow_down"),
        (r"^(?:slow\s+down)\s*(?:the\s+)?(?:video|playback)?$", "slow_down"),

        # Quality & Settings menu (e.g. "open video settings", "video quality", "change youtube quality")
        (r"^(?:open|change|adjust|show)?\s*(?:the\s+)?(?:video\s+|youtube\s+)?(?:settings|quality|video\s+quality|quality\s+settings)$", "settings"),

        # Captions / Subtitles / CC (e.g. "turn on captions", "toggle subtitles", "enable cc")
        (r"^(?:toggle|turn\s+on|turn\s+off|enable|disable|show|hide)?\s*(?:the\s+)?(?:captions|subtitles|closed\s+captions|cc)$", "captions"),

        # Theater Mode
        (r"^(?:toggle|enable|disable|open|enter|exit)?\s*(?:the\s+)?theater\s+mode$", "theater"),

        # Miniplayer
        (r"^(?:toggle|enable|disable|open|enter|exit)?\s*(?:the\s+)?mini\s*player$", "miniplayer"),

        # Forward (e.g. "move song forward for 5 seconds", "move the video forward", "fast forward 20 seconds", "forward song 10s")
        (r"^(?:move|go|skip|fast\s*forward|forward)\s+(?:the\s+)?(?:song|video|music|track|playback)?\s*(?:forward|ahead)?(?:\s+(?:by|for|to)\s+)?(?:\s*(?P<sec>\d+)\s*(?:sec|secs|seconds?|s)?)?$", "forward"),
        (r"^(?:fast\s*forward|forward|skip\s*ahead)(?:\s+(?:the\s+)?(?:song|video|music|track))?(?:\s+(?:by|for|to)\s+)?(?:\s*(?P<sec>\d+)\s*(?:sec|secs|seconds?|s)?)?$", "forward"),

        # Backward / Rewind (e.g. "move song backward for 5 seconds", "rewind song 10 seconds", "move video backwards")
        (r"^(?:move|go|rewind|back)\s+(?:the\s+)?(?:song|video|music|track|playback)?\s*(?:backward|backwards|back)?(?:\s+(?:by|for|to)\s+)?(?:\s*(?P<sec>\d+)\s*(?:sec|secs|seconds?|s)?)?$", "backward"),
        (r"^(?:rewind|go\s*back)(?:\s+(?:the\s+)?(?:song|video|music|track))?(?:\s+(?:by|for|to)\s+)?(?:\s*(?P<sec>\d+)\s*(?:sec|secs|seconds?|s)?)?$", "backward"),

        # Fullscreen (e.g. "make video fullscreen", "fullscreen video", "fullscreen")
        (r"^(?:make\s+)?(?:the\s+)?(?:video\s+)?(?:fullscreen|maximize)(?:\s+(?:the\s+)?video)?$", "fullscreen"),
        (r"^(?:exit|toggle)\s+fullscreen$", "fullscreen"),

        # Mute / Unmute
        (r"^(?:mute|unmute)\s+(?:the\s+)?(?:video|audio|youtube)$", "mute"),
    ]

    # Open YouTube Homepage
    YOUTUBE_OPEN_PATTERNS = [
        r"^(?:open|launch|start|show|go\s+to)\s+(?:youtube|yt)$",
    ]

    # Instagram Reels Patterns
    INSTAGRAM_REELS_PATTERNS = [
        r"^(?:open|play|show|watch|start|launch|view)?\s*(?:instagram|insta|ig)?\s*(?:and\s+)?(?:play|show|watch|open|view|start)?\s*(?:the\s+)?(?:reels?|reals?|rios?|videos?|clips?|feed|wheels?|re|res)(?:\s+(?:on|in)\s+(?:instagram|insta|ig))?$",
        r"^(?:open|launch|start)\s+(?:instagram|insta|ig)\s+and\s+(?:play|watch|show|view)(?:\s+the)?(?:\s+(?:reels?|reals?|rios?|videos?|re|res))?$",
        r"^(?:play|open|show|watch)\s+(?:the\s+)?(?:reels?|reals?|rios?|re|res|instagram\s+reels?|insta\s+reels?)$",
        r"^(?:reels?|reals?|rios?|instagram\s+reels?|insta\s+reels?)$",
    ]

    # Instagram Native Auto-Scroll Control Patterns
    INSTAGRAM_NATIVE_AUTOSCROLL_PATTERNS = [
        (r"^(?:turn\s+on|enable|start|activate)\s+(?:native\s+)?(?:instagram\s+|insta\s+)?(?:reels?\s+)?auto\s*scroll(?:ing)?$", True),
        (r"^(?:turn\s+off|disable|stop|deactivate)\s+(?:native\s+)?(?:instagram\s+|insta\s+)?(?:reels?\s+)?auto\s*scroll(?:ing)?$", False),
        (r"^(?:native\s+)?(?:instagram\s+|insta\s+)?(?:reels?\s+)?auto\s*scroll(?:ing)?\s+(?:on|enable|start|active)$", True),
        (r"^(?:native\s+)?(?:instagram\s+|insta\s+)?(?:reels?\s+)?auto\s*scroll(?:ing)?\s+(?:off|disable|stop|inactive)$", False),
        (r"^(?:native\s+)?(?:instagram\s+|insta\s+)?(?:reels?\s+)?auto\s*scroll(?:ing)?$", True),
    ]

    # Instagram Reel Manual Playback Controls
    INSTAGRAM_REEL_CONTROL_PATTERNS = [
        (r"^(?:next|scroll(?:\s+down)?|forward|skip)(?:\s+(?:the\s+)?(?:reels?|reals?|reads?|wheels?|clips?|post))?$", "next"),
        (r"^(?:prev|previous|last|scroll\s+up|back|backward)(?:\s+(?:the\s+)?(?:reels?|reals?|reads?|wheels?|clips?|post))?$", "prev"),
        (r"^(?:pause|stop|halt|freeze)\s+(?:the\s+)?(?:reels?|reals?|reads?|wheels?|instagram\s+reel)$", "pause"),
        (r"^(?:pause|stop|halt|freeze)\s+(?:the\s+)?(?:reel|reels)$", "pause"),
        (r"^(?:resume|unpause)\s+(?:the\s+)?(?:reels?|reals?|reads?|wheels?|instagram\s+reel)$", "resume"),
        (r"^(?:resume|unpause)\s+(?:the\s+)?(?:reel|reels)$", "resume"),
        (r"^(?:mute|unmute)\s+(?:the\s+)?(?:reels?|reals?|reads?|wheels?|instagram\s+reel)$", "mute"),
        (r"^(?:like|heart)\s+(?:the\s+)?(?:reels?|reals?|reads?|wheels?|instagram\s+reel|post)$", "like"),
    ]

    # Instagram DMs / Inbox Patterns
    INSTAGRAM_INBOX_PATTERNS = [
        r"^(?:open|show|go\s+to|view|check)\s+(?:instagram|insta|ig)\s*(?:dms?|direct\s*messages?|inbox|chats?)$",
        r"^(?:open|show|go\s+to|view|check)\s+(?:dms?|direct\s*messages?|inbox)\s+(?:on|in)\s+(?:instagram|insta|ig)$",
    ]

    # Instagram Messaging (Direct Messages)
    INSTAGRAM_DM_PATTERNS = [
        r"^(?:open\s+)?(?:instagram|insta|ig)?\s*(?:and\s+)?(?:send\s+)?(?:dm|direct\s+message)\s+(?:to\s+)?@?(?P<target>[a-zA-Z0-9._]+)\s+(?:saying|with|that|message|:)\s*(?P<msg>.+)$",
        r"^dm\s+@?(?P<target>[a-zA-Z0-9._]+)(?:\s+(?:on|via)\s+(?:instagram|insta|ig))?\s*(?::|saying|that)?\s*(?P<msg>.+)$",
        r"^send\s+(?:a\s+)?(?:dm|direct\s+message)\s+to\s+@?(?P<target>[a-zA-Z0-9._]+)\s+(?:saying|that|:)\s*(?P<msg>.+)$",
        r"^(?:send\s+message|message)\s+@?(?P<target>[a-zA-Z0-9._]+)\s+(?:on|via)\s+(?:instagram|insta|ig)\s*(?::|saying|that)?\s*(?P<msg>.+)$",
        r"^(?:send|sent)\s+(?P<msg>.+?)\s+to\s+@?(?P<target>[a-zA-Z0-9._]+)\s+(?:on|via|in)\s+(?:instagram|insta|ig)$",
    ]

    # Instagram Search User / Profile
    INSTAGRAM_SEARCH_PATTERNS = [
        r"^(?:search|find|lookup|open\s+profile\s+of|view\s+profile\s+of)\s+@?(?P<username>[a-zA-Z0-9._]+)\s+(?:on|in)\s+(?:instagram|insta|ig)$",
        r"^(?:open|show)\s+(?:instagram|insta|ig)\s+profile\s+(?:of\s+)?@?(?P<username>[a-zA-Z0-9._]+)$",
    ]

    # Instagram Open Base App
    INSTAGRAM_OPEN_PATTERNS = [
        r"^(?:open|launch|start|show)\s+(?:instagram|insta|ig)$",
    ]

    # Explicit WhatsApp Messaging Patterns
    WHATSAPP_SEND_EXPLICIT_PATTERNS = [
        r"^(?:open|launch|start)?\s*(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)\s*(?:and\s+)?(?:send|sent)\s+(?:a\s+message\s+)?(?:to\s+)?(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?:saying|that|with\s+text)\s*(?P<msg>.+)$",
        r"^(?:open|launch|start)?\s*(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)\s*(?:and\s+)?(?:send|sent|sending|say|tell|message|msg|text)\s+(?P<msg>.+?)\s+to\s+(?P<target>[a-zA-Z0-9+_\- ]+)$",
        r"^(?:open|launch|start)?\s*(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)\s*(?:and\s+)?(?:send|sent)\s+to\s+(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?:saying|message|msg|:)\s*(?P<msg>.+)$",
        r"^(?:send|sent)\s+(?:a\s+message\s+)?(?:to\s+)?(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?:saying|that|with\s+text)\s*(?P<msg>.+?)\s+(?:on|via|in)\s+(?:whatsapp|whatapp|wa)$",
        r"^(?:send|sent|sending|say|tell|message|msg|text)\s+(?P<msg>.+?)\s+to\s+(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?:on|via|through|using)\s+(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)$",
        r"^(?:send|sent)\s+to\s+(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?:saying|message|msg|:)\s*(?P<msg>.+?)\s+(?:on|via|in)\s+(?:whatsapp|whatapp|wa)$",
        r"^(?:message|text|dm)\s+(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?P<msg>.+?)\s+(?:on|via|through|using)\s+(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)$",
        r"^(?:send|sent)\s+(?:a\s+)?(?:whatsapp|whatapp|wa)\s+(?:message|msg|text)?\s*(?:to\s+)?(?P<target>[a-zA-Z0-9+_\- ]+?)\s*(?::|saying|that|with\s+text)\s*(?P<msg>.+)$",
        r"^(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)\s+(?P<target>[a-zA-Z0-9+_\- ]+?)\s*(?::|saying|that)\s*(?P<msg>.+)$",
        r"^(?:open|launch|start)?\s*(?:whatsapp|whatapp|wa)\s*(?:and\s+)?(?:send|sent|text|message)\s+to\s+(?P<target>[a-zA-Z0-9+_\- ]+)$",
        r"^(?:open|launch|start)?\s*(?:whatsapp|whatapp|wa)\s*(?:and\s+)?(?:send|sent|text|message)\s+(?:a\s+message\s+)?(?:saying\s+)?(?!to\s+)(?P<msg>.+?)(?:\s+to)?$",
        r"^(?:open|launch|start)?\s*(?:whatsapp|whatapp|wa)\s*(?:and\s+)?(?:send|sent|text|message)$",
    ]

    # Explicit WhatsApp Deletion Patterns
    WHATSAPP_DELETE_EXPLICIT_PATTERNS = [
        r"^(?:open|launch)?\s*(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)\s*(?:and\s+)?(?:delete|remove|unsend|clear)\s+(?:the\s+)?(?:message|msg|text)?\s*(?P<msg>.+?)?\s*(?:sent\s+to|from|to|for|in\s+chat\s+with)\s+(?P<target>[a-zA-Z0-9+_\- ]+?)$",
        r"^(?:delete|remove|unsend)\s+(?:the\s+)?(?:message|msg|text)\s+(?:to|for|in\s+chat\s+with|sent\s+to)\s+(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?:on|in|from)\s+(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)$",
    ]

    # Explicit WhatsApp Call & Chat Patterns
    WHATSAPP_CALL_PATTERNS = [
        r"^(?:start\s+)?(?:a\s+)?(?P<call_type>video|voice)?\s*call\s+(?:with|to)?\s*(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?:on|via)\s+(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)$",
        r"^(?:video\s+call|call)\s+(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?:on|via)\s+(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)$",
    ]

    WHATSAPP_OPEN_CHAT_PATTERNS = [
        r"^(?:open|go\s+to)\s+(?:chat\s+with\s+|conversation\s+with\s+)?(?P<target>[a-zA-Z0-9+_\- ]+?)\s+(?:on|in)\s+(?:whatsapp|whatapp|whatapps|whatsapps|watsapp|watapp|wa)$",
    ]

    # Google Chrome Search Patterns (Evaluated after specific apps)
    CHROME_SEARCH_PATTERNS = [
        # "open chrome and search youtube" / "open chrome and search best laptops 2026"
        r"^(?:open|launch|start)?\s*(?:google\s+)?(?:chrome|browser)\s*(?:and\s+)?(?:search|find|lookup|google)\s+(?:for\s+)?(?P<query>.+?)(?:\s+(?:on|in)\s+(?:chrome|google|browser))?$",
        
        # "search best cafes near me on chrome" / "google best python libraries"
        r"^(?:search|lookup)\s+(?P<query>.+?)\s+(?:on|in|using)\s+(?:chrome|google|browser)$",
        r"^google\s+(?P<query>.+)$",
        r"^search\s+(?:for|google\s+for)\s+(?P<query>.+)$",
    ]

    # Generic Unspecified Send Intent
    GENERIC_SEND_NO_APP_PATTERNS = [
        r"^(?:send|sent|tell|message)\s+(?P<msg>.+?)\s+to\s+(?P<target>[a-zA-Z0-9+_\- ]+)$",
        r"^(?:send|sent)\s+(?:a\s+)?(?:message|msg|text)\s+to\s+(?P<target>[a-zA-Z0-9+_\- ]+)(?:\s*(?:saying|that|:)\s*(?P<msg>.+))?$",
    ]

    SYSTEM_STAT_PATTERNS = [
        r"(check|show|get|display|what is|tell me)\s+(my\s+)?(system\s+)?(metrics|stats|status|performance|info|specs|hardware)",
        r"how\s+much\s+(ram|memory|cpu|disk)\s+(is\s+used|used|free|available|load)",
    ]

    TIMER_PATTERNS = [
        r"^(set|start)\s+(a\s+)?(timer|countdown|reminder|alarm)\s+(for\s+)?(?P<num>\d+)\s*(?P<unit>seconds?|secs?|minutes?|mins?|hours?|hrs?)(?:\s*(?:to|that|for|about)\s*(?P<msg>.+))?$",
        r"^remind\s+me\s+in\s+(?P<num>\d+)\s*(?P<unit>seconds?|secs?|minutes?|mins?|hours?|hrs?)(?:\s*(?:to|that)\s*(?P<msg>.+))?$",
    ]

    VOLUME_CONTROL_PATTERNS = [
        # Set volume to X% / value (e.g. 'set volume to 50%', 'increase volume to 80%', 'change volume to 70', 'put volume to 40%')
        (r"^(?:set|change|put|increase|decrease|turn|adjust)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)\s+to\s+(?P<val>\d+)\s*%?$", "set_pct"),
        (r"^(?:volume|sound|audio)\s+(?:to\s+)?(?P<val>\d+)\s*%?$", "set_pct"),

        # Set volume to max / min
        (r"^(?:set|change|put|turn)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)\s+(?:to\s+)?(?P<val>max|maximum|full|100%?)$", "set_max"),
        (r"^(?:volume|sound)\s+(?:to\s+)?(?P<val>max|maximum|full)$", "set_max"),
        (r"^(?:set|change|put|turn)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)\s+(?:to\s+)?(?P<val>min|minimum|zero|0%?)$", "set_min"),
        (r"^(?:volume|sound)\s+(?:to\s+)?(?P<val>min|minimum|zero)$", "set_min"),

        # Increase / Turn up / Boost (e.g. 'increase volume', 'increase the volume', 'turn up volume by 20%', 'volume up')
        (r"^(?:increase|raise|turn\s+up|boost|up)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)(?:\s+(?:by\s+)?(?P<val>\d+)\s*%?)?$", "increase"),
        (r"^(?:volume|sound|audio)\s+(?:up|raise|boost)$", "increase"),

        # Decrease / Lower / Reduce / Turn down (e.g. 'decrease volume', 'decrease the volume', 'lower the sound by 15%', 'volume down')
        (r"^(?:decrease|lower|turn\s+down|reduce|down)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)(?:\s+(?:by\s+)?(?P<val>\d+)\s*%?)?$", "decrease"),
        (r"^(?:volume|sound|audio)\s+(?:down|lower|reduce)$", "decrease"),

        # Mute / Unmute
        (r"^(?:mute|silence)\s*(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)?$", "mute"),
        (r"^(?:unmute)\s*(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)?$", "unmute"),
    ]

    BRIGHTNESS_CONTROL_PATTERNS = [
        # Set brightness to X% / value (e.g. 'set brightness to 50%', 'increase brightness to 80%', 'change brightness to 70', 'put brightness to 40%')
        (r"^(?:set|change|put|increase|decrease|turn|adjust)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness\s+to\s+(?P<val>\d+)\s*%?$", "set_pct"),
        (r"^(?:brightness|screen\s+brightness|display\s+brightness)\s+(?:to\s+)?(?P<val>\d+)\s*%?$", "set_pct"),

        # Set brightness to max / min
        (r"^(?:set|change|put|turn)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness\s+(?:to\s+)?(?P<val>max|maximum|full|100%?)$", "set_max"),
        (r"^(?:brightness|screen\s+brightness)\s+(?:to\s+)?(?P<val>max|maximum|full)$", "set_max"),
        (r"^(?:set|change|put|turn)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness\s+(?:to\s+)?(?P<val>min|minimum|zero|0%?|lowest)$", "set_min"),
        (r"^(?:brightness|screen\s+brightness)\s+(?:to\s+)?(?P<val>min|minimum|zero|lowest)$", "set_min"),

        # Increase / Turn up / Boost (e.g. 'increase brightness', 'increase the brightness', 'turn up brightness by 20%', 'brightness up')
        (r"^(?:increase|raise|turn\s+up|boost|up)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness(?:\s+(?:by\s+)?(?P<val>\d+)\s*%?)?$", "increase"),
        (r"^(?:brightness|screen\s+brightness|display\s+brightness)\s+(?:up|raise|boost)$", "increase"),

        # Decrease / Lower / Reduce / Turn down / Dim (e.g. 'decrease brightness', 'decrease the brightness', 'lower the brightness by 15%', 'brightness down', 'dim the screen')
        (r"^(?:decrease|lower|turn\s+down|reduce|down|dim)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness(?:\s+(?:by\s+)?(?P<val>\d+)\s*%?)?$", "decrease"),
        (r"^(?:dim)\s+(?:the\s+)?(?:screen|display|monitor)(?:\s+(?:by\s+)?(?P<val>\d+)\s*%?)?$", "decrease"),
        (r"^(?:brightness|screen\s+brightness|display\s+brightness)\s+(?:down|lower|reduce)$", "decrease"),
    ]

    APP_LAUNCH_PATTERNS = [
        r"^(open|launch|start|run)\s+(?P<app_name>.+)$",
    ]

    APP_CLOSE_PATTERNS = [
        r"^(?:close|exit|quit|kill|terminate|shut\s*down)\s+(?:the\s+)?(?P<app_name>.+?)(?:\s+(?:app|application|tab|window|software|program))?$",
        r"^(?:close|exit|quit|kill)\s+(?P<app_name>.+)$",
    ]

    WAKE_PATTERNS = [
        r"^(?:hello|hi|hey|ok|okay)?[\s,!\.\-]*(?:alexa|agent)[\s,!\.\-]*(?:how\s+are\s+you|are\s+you\s+there|what\s+can\s+you\s+do)?[\s,!\.\-]*$",
        r"^(?:hello|hi|hey)[\s,!\.\-]*(?:alexa|agent)[\s,!\.\-]*$",
        r"^(?:alexa|agent)[\s,!\.\-]*$",
    ]

    STOP_PATTERNS = [
        r"^(?:stop|bye|goodbye|exit|cancel|sleep|shut\s*down)[\s,!\.\-]*(?:alexa|agent|listening|voice)?[\s,!\.\-]*$",
        r"^(?:alexa|agent)[\s,!\.\-]*(?:stop|bye|goodbye|sleep|exit|cancel)[\s,!\.\-]*$",
        r"^stop[\s,!\.\-]*listening[\s,!\.\-]*$",
        r"^stop[\s,!\.\-]*alexa[\s,!\.\-]*$",
        r"^alexa[\s,!\.\-]*stop[\s,!\.\-]*$",
    ]

    def evaluate(self, user_input: str) -> Optional[AgentResponse]:
        text = user_input.strip()
        
        # Normalize common voice recognition & typing typos
        clean_text = re.sub(r"\b(puase|pouse|pase|puse|paus)\b", "pause", text, flags=re.I)
        clean_text = re.sub(r"\b(sop|stopp|stope)\b", "stop", clean_text, flags=re.I)
        clean_text = re.sub(r"\b(foward|forwrd|forword)\b", "forward", clean_text, flags=re.I)
        clean_text = re.sub(r"\b(rewwind|reewind)\b", "rewind", clean_text, flags=re.I)
        clean_text = re.sub(r"\b(add|adds)\b", "ad", clean_text, flags=re.I)
        lower_text = clean_text.lower()

        # 0a. Stop Listening Check
        for pat in self.STOP_PATTERNS:
            if re.match(pat, clean_text, re.IGNORECASE):
                return AgentResponse(
                    response_text="🛑 **Stopped continuous listening.**\n\nSay *\"Hello Alexa\"* or *\"Hi Alexa\"* whenever you need me!",
                    spoken_text="Stopped listening. Say Hello Alexa whenever you need me.",
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 0b. Wake Word Standalone Check
        for pat in self.WAKE_PATTERNS:
            if re.match(pat, clean_text, re.IGNORECASE):
                return AgentResponse(
                    response_text="🎙️ **I am listening.** How can I help you?\n\n*Examples:*\n- *'Play Believer on YouTube'*\n- *'Pause song'*\n- *'Open WhatsApp and send hi to Karan'*\n- *'Stop Alexa'* (to stop listening)",
                    spoken_text="Yes, I am listening. How can I help you?",
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 0c. Strip optional leading wake word from compound commands (e.g. "alexa, play...")
        stripped = re.sub(r"^(?:hello|hi|hey|ok|okay)?\s*(?:alexa|agent)[,!\s]+", "", clean_text, flags=re.I).strip()
        if stripped and stripped.lower() != clean_text.lower():
            clean_text = stripped
            text = clean_text
            lower_text = clean_text.lower()

        # Standalone command words
        if lower_text in {"open", "launch", "start", "run"}:
            return AgentResponse(
                response_text="❓ **Please specify the app or website you would like to open.**\n\n*Examples:*\n- *'Open YouTube'*\n- *'Open Chrome and search best music 2026'*\n- *'Open WhatsApp'*\n- *'Open Instagram'*",
                spoken_text="Please specify what you would like to open or search.",
                provider_used="offline_rules",
                is_offline_fallback=True
            )

        if lower_text in {"send", "sent", "message", "tell"}:
            return AgentResponse(
                response_text="❓ **Please specify the message, contact, and application.**\n\n*Examples:*\n- *'Open WhatsApp and send hi to Karan'*\n- *'Send DM to alex_99 saying Hello on Instagram'*",
                spoken_text="Please specify what message to send and which app to use.",
                provider_used="offline_rules",
                is_offline_fallback=True
            )

        # 1. Greetings & Help
        for pat in self.GREETING_PATTERNS:
            if re.search(pat, lower_text):
                msg = (
                    "👋 **Hello! I am your Universal Personal AI Assistant.**\n\n"
                    "I support voice and text commands for Chrome Web Search, YouTube, WhatsApp, and Instagram:\n\n"
                    "🌐 **Google Chrome & Web Search**:\n"
                    "- *'Open Chrome and search latest AI news'*\n"
                    "- *'Search YouTube for Believer and play it'*\n"
                    "- *'Google weather in Mumbai today'*\n\n"
                    "▶️ **YouTube & Media**:\n"
                    "- *'Open YouTube'*\n"
                    "- *'Play Shape of You on YouTube'*\n"
                    "- *'Search YouTube for Python tutorial'*\n\n"
                    "🟢 **WhatsApp (Explicit App Commands)**:\n"
                    "- *'Open WhatsApp and send hi to Karan'*\n"
                    "- *'Send hi to Karan on WhatsApp'*\n"
                    "- *'Open WhatsApp and delete message hello sent to Karan'*\n\n"
                    "🟣 **Instagram (Explicit App Commands)**:\n"
                    "- *'Open Instagram and play the reel'*\n"
                    "- *'Send DM to alex_99 saying Let’s meet at 5pm'*\n"
                    "- *'Search cristiano on Instagram'*"
                )
                return AgentResponse(
                    response_text=msg,
                    spoken_text="Hello! How can I assist you with Chrome search, YouTube, WhatsApp, or Instagram today?",
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 2a. Instagram Native Auto-Scroll Controls (e.g. "turn on auto scroll", "turn off auto scroll", "enable auto scroll", "disable auto scroll")
        for pat, enable_val in self.INSTAGRAM_NATIVE_AUTOSCROLL_PATTERNS:
            if re.match(pat, clean_text, re.IGNORECASE) or re.match(pat, text, re.IGNORECASE):
                res = platform_tools.control_native_instagram_autoscroll(enable=enable_val)
                spoken = res.output.replace("🔄", "").replace("⏹️", "").replace("⚠️", "").replace("🔒", "").strip()
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=spoken,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 2b. Instagram Reel Manual Playback Controls (e.g. "next reel", "previous reel", "pause reel", "resume reel", "like reel", "mute reel")
        for pat, act in self.INSTAGRAM_REEL_CONTROL_PATTERNS:
            if re.match(pat, clean_text, re.IGNORECASE) or re.match(pat, text, re.IGNORECASE):
                res = platform_tools.control_instagram_reels(act)
                spoken = res.output.replace("🎬", "").replace("⏭️", "").replace("⏮️", "").replace("⏸️", "").replace("▶️", "").replace("🔇", "").replace("❤️", "").replace("🔄", "").replace("⏹️", "").strip()
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=spoken,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 3. YouTube Controls, Speed, Quality, Captions, Modes & Ad Skipping (e.g. "skip ad", "stop video", "move song forward for 5 seconds", "play faster", "set speed to 1.5x", "captions", "settings")
        for pat, action in self.YOUTUBE_CONTROL_PATTERNS:
            match = re.match(pat, clean_text, re.IGNORECASE)
            if match:
                if action == "skip_ad":
                    res = platform_tools.skip_youtube_ad()
                    return AgentResponse(
                        response_text=res.output,
                        spoken_text="Skipped advertisement.",
                        tool_calls=[res],
                        provider_used="offline_rules",
                        is_offline_fallback=True
                    )
                else:
                    sec_str = match.groupdict().get("sec") if match.groupdict() else None
                    seconds = int(sec_str) if sec_str else 10
                    spd_str = match.groupdict().get("spd") if match.groupdict() else None
                    speed = float(spd_str) if spd_str and spd_str.replace(".", "").isdigit() else None
                    res = platform_tools.control_youtube_playback(action=action, seconds=seconds, speed=speed)
                    spoken = res.output.split("(")[0].replace("⏩", "").replace("⏪", "").replace("⏸️", "").replace("⚡", "").replace("🐢", "").replace("💬", "").replace("🎭", "").replace("📱", "").replace("⚙️", "").replace("🖥️", "").replace("🔇", "").strip()
                    return AgentResponse(
                        response_text=res.output,
                        spoken_text=spoken,
                        tool_calls=[res],
                        provider_used="offline_rules",
                        is_offline_fallback=True
                    )

        # 4. YouTube Playback & Search
        for pat in self.YOUTUBE_PLAY_PATTERNS:
            match = re.match(pat, text, re.IGNORECASE)
            if match:
                query = match.group("query").strip()
                res = platform_tools.play_youtube_video(song_or_video=query)
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=f"Playing {query} on YouTube.",
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 5. Open YouTube Homepage
        for pat in self.YOUTUBE_OPEN_PATTERNS:
            if re.match(pat, text, re.IGNORECASE):
                res = platform_tools.open_youtube()
                return AgentResponse(
                    response_text=res.output,
                    spoken_text="Opening YouTube.",
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 6. Instagram Reels (Open & Play)
        for pat in self.INSTAGRAM_REELS_PATTERNS:
            if re.match(pat, clean_text, re.IGNORECASE) or re.match(pat, text, re.IGNORECASE):
                res = platform_tools.open_instagram_reels()
                return AgentResponse(
                    response_text=res.output,
                    spoken_text="Opening Instagram Reels and playing reels.",
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 5. Instagram DMs / Inbox
        for pat in self.INSTAGRAM_INBOX_PATTERNS:
            if re.match(pat, clean_text, re.IGNORECASE) or re.match(pat, text, re.IGNORECASE):
                res = platform_tools.open_instagram_dms()
                return AgentResponse(
                    response_text=res.output,
                    spoken_text="Opening Instagram Direct Messages.",
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 6. Instagram Direct Messages (e.g. "send DM to alex_99 saying hi")
        for pat in self.INSTAGRAM_DM_PATTERNS:
            match = re.match(pat, clean_text, re.IGNORECASE) or re.match(pat, text, re.IGNORECASE)
            if match:
                target = match.group("target").strip()
                msg = match.group("msg").strip()
                res = platform_tools.send_instagram_dm(target=target, message=msg, auto_send=True)
                spoken = f"Opening Instagram to send DM to {target}." if res.success else res.output
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=spoken,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 7. Instagram Search / Profile
        for pat in self.INSTAGRAM_SEARCH_PATTERNS:
            match = re.match(pat, text, re.IGNORECASE)
            if match:
                username = match.group("username").strip()
                res = platform_tools.search_instagram_user(username=username)
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=f"Opening Instagram profile for {username}." if res.success else res.output,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 8. Instagram Open Base App / Page
        for pat in self.INSTAGRAM_OPEN_PATTERNS:
            if re.match(pat, text, re.IGNORECASE):
                res = platform_tools.open_instagram_profile()
                return AgentResponse(
                    response_text=res.output,
                    spoken_text="Opening Instagram.",
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 9. WhatsApp Deletion (Explicitly specified)
        for pat in self.WHATSAPP_DELETE_EXPLICIT_PATTERNS:
            match = re.match(pat, text, re.IGNORECASE)
            if match:
                target = match.group("target").strip()
                msg = (match.groupdict().get("msg") or "").strip()
                res = platform_tools.delete_whatsapp_message(target=target, message_hint=msg if msg else None)
                spoken = f"Opening WhatsApp to delete message with {target}." if res.success else res.output
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=spoken,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 10. WhatsApp Messaging (Explicitly specified)
        for pat in self.WHATSAPP_SEND_EXPLICIT_PATTERNS:
            match = re.match(pat, text, re.IGNORECASE)
            if match:
                gd = match.groupdict()
                target = gd.get("target")
                raw_msg = gd.get("msg")
                
                target = target.strip() if target else None
                raw_msg = raw_msg.strip() if raw_msg else ""
                
                clean_msg = re.sub(r"^(?:message|msg|text)\s+", "", raw_msg, flags=re.I)
                clean_msg = re.sub(r"\s+(?:message|msg|text)$", "", clean_msg, flags=re.I).strip()
                if not clean_msg:
                    clean_msg = raw_msg

                # Full message + target
                if target and clean_msg:
                    res = platform_tools.send_whatsapp_message(target=target, message=clean_msg, auto_send=True)
                    spoken = f"Opening WhatsApp and sending {clean_msg} to {target}." if res.success else res.output
                    return AgentResponse(
                        response_text=res.output,
                        spoken_text=spoken,
                        tool_calls=[res],
                        provider_used="offline_rules",
                        is_offline_fallback=True
                    )
                # Target only (no message specified)
                elif target and not clean_msg:
                    res = platform_tools.open_whatsapp_chat(target=target)
                    spoken = f"Opening WhatsApp chat with {target}. What would you like to say?"
                    return AgentResponse(
                        response_text=f"💬 **Opening WhatsApp chat with {target}.** What would you like to say?",
                        spoken_text=spoken,
                        tool_calls=[res],
                        provider_used="offline_rules",
                        is_offline_fallback=True
                    )
                # Message only (no target specified, e.g. "open WhatsApp and send hi to")
                else:
                    res = platform_tools.launch_application("whatsapp")
                    if clean_msg and clean_msg.lower() not in {"to", "message", "msg", "a message"}:
                        resp_txt = f"💬 **Opening WhatsApp.** Who would you like to send *\"{clean_msg}\"* to?"
                        spoken = f"Opening WhatsApp. Who would you like to send {clean_msg} to?"
                    else:
                        resp_txt = "💬 **Opening WhatsApp.**"
                        spoken = "Opening WhatsApp now."
                    return AgentResponse(
                        response_text=resp_txt,
                        spoken_text=spoken,
                        tool_calls=[res],
                        provider_used="offline_rules",
                        is_offline_fallback=True
                    )

        # 11. WhatsApp Call
        for pat in self.WHATSAPP_CALL_PATTERNS:
            match = re.match(pat, text, re.IGNORECASE)
            if match:
                target = match.group("target").strip()
                call_type = match.groupdict().get("call_type") or "voice"
                res = platform_tools.call_whatsapp_contact(target=target, call_type=call_type)
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=res.output,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 12. WhatsApp Open Chat
        for pat in self.WHATSAPP_OPEN_CHAT_PATTERNS:
            match = re.match(pat, text, re.IGNORECASE)
            if match:
                target = match.group("target").strip()
                res = platform_tools.open_whatsapp_chat(target=target)
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=res.output,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 13. Google Chrome Search
        for pat in self.CHROME_SEARCH_PATTERNS:
            match = re.match(pat, text, re.IGNORECASE)
            if match:
                query = match.group("query").strip()
                if query.lower() in {"youtube", "yt"}:
                    res = platform_tools.open_youtube()
                    return AgentResponse(
                        response_text=res.output,
                        spoken_text="Opening YouTube.",
                        tool_calls=[res],
                        provider_used="offline_rules",
                        is_offline_fallback=True
                    )
                res = platform_tools.search_google_chrome(query=query)
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=f"Searching Google for {query}.",
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 14. Generic Send Request with NO App Specified
        for pat in self.GENERIC_SEND_NO_APP_PATTERNS:
            match = re.match(pat, text, re.IGNORECASE)
            if match:
                target = match.group("target").strip()
                msg = (match.groupdict().get("msg") or "message").strip()
                resp = (
                    f"💬 **Which app would you like to send this message through?**\n\n"
                    f"You requested to send *\"{msg}\"* to **{target}**, but didn't specify the app.\n\n"
                    f"Please specify:\n"
                    f"- 🟢 *'Open WhatsApp and send {msg} to {target}'* (or *'Send {msg} to {target} on WhatsApp'*)\n"
                    f"- 🟣 *'Send DM to {target} saying {msg} on Instagram'*"
                )
                spoken = f"Which app would you like to use to send this message to {target}? WhatsApp or Instagram?"
                return AgentResponse(
                    response_text=resp,
                    spoken_text=spoken,
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 15. System Metrics
        for pat in self.SYSTEM_STAT_PATTERNS:
            if re.search(pat, lower_text):
                res = platform_tools.get_system_metrics()
                return AgentResponse(
                    response_text=f"### System Metrics\n\n{res.output}",
                    spoken_text="Here is your system status.",
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 16. Timer / Reminder
        for pat in self.TIMER_PATTERNS:
            match = re.match(pat, lower_text)
            if match:
                num = int(match.group("num"))
                unit = match.group("unit").lower()
                msg = match.groupdict().get("msg") or "Timer finished!"
                multiplier = 60 if "min" in unit else (3600 if "hour" in unit or "hr" in unit else 1)
                duration_seconds = num * multiplier
                res = platform_tools.set_timer_or_reminder(duration_seconds=duration_seconds, message=msg)
                return AgentResponse(
                    response_text=f"⏰ **Timer Set**: {res.output}",
                    spoken_text=f"Timer set for {num} {unit}.",
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 17. Media & System Audio Volume Controls ("increase volume", "decrease volume", "set volume to 50%", "mute", "unmute")
        for pat, action in self.VOLUME_CONTROL_PATTERNS:
            m = re.match(pat, clean_text, re.IGNORECASE)
            if m:
                val = m.groupdict().get("val") if m.groupdict() else None
                step = int(val) if val and val.isdigit() and action in {"increase", "decrease"} else None
                level = int(val) if val and val.isdigit() and action == "set_pct" else None
                res = platform_tools.control_media_volume(action=action, level=level, step=step)
                spoken = res.output.replace("🔊", "").replace("🔉", "").replace("🔇", "").strip()
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=spoken,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 18. Display & Screen Brightness Controls ("increase brightness", "decrease brightness", "set brightness to 50%", "dim screen")
        for pat, action in self.BRIGHTNESS_CONTROL_PATTERNS:
            m = re.match(pat, clean_text, re.IGNORECASE)
            if m:
                val = m.groupdict().get("val") if m.groupdict() else None
                step = int(val) if val and val.isdigit() and action in {"increase", "decrease"} else None
                level = int(val) if val and val.isdigit() and action == "set_pct" else None
                res = platform_tools.control_screen_brightness(action=action, level=level, step=step)
                spoken = res.output.replace("☀️", "").replace("🌙", "").strip()
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=spoken,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 19. Generic App & Window Close Intent (e.g. "close whatsapp", "close youtube", "close chrome", "close spotify", "close video", "exit discord")
        for pat in self.APP_CLOSE_PATTERNS:
            match = re.match(pat, clean_text, re.IGNORECASE)
            if match:
                app_name = match.group("app_name").strip()
                res = platform_tools.close_application(app_name)
                spoken = res.output.replace("🛑", "").strip()
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=spoken,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        # 20. Generic App Launch & Compound Intent Safety
        for pat in self.APP_LAUNCH_PATTERNS:
            match = re.match(pat, lower_text)
            if match:
                app_name = match.group("app_name").strip()

                # If compound sentence with "and", "search", "play", "send", "text", "message"
                if any(w in app_name for w in [" and ", " search ", " play ", " send ", " text ", " message "]):
                    if "whatsapp" in app_name or "wa" in app_name:
                        send_m = re.search(r"(?:send|text|message)\s+(?:a\s+message\s+)?(?P<msg>.+?)\s+to\s+(?P<target>[a-zA-Z0-9+_\- ]+)$", app_name, re.I)
                        if send_m:
                            t = send_m.group("target").strip()
                            m = send_m.group("msg").strip()
                            res = platform_tools.send_whatsapp_message(target=t, message=m, auto_send=True)
                            return AgentResponse(response_text=res.output, spoken_text=f"Opening WhatsApp and sending {m} to {t}.", tool_calls=[res], provider_used="offline_rules", is_offline_fallback=True)

                        partial_m = re.search(r"(?:send|text|message)\s+(?:a\s+message\s+)?(?:saying\s+)?(?P<msg>.+?)(?:\s+to)?$", app_name, re.I)
                        clean_msg = partial_m.group("msg").strip() if partial_m else ""
                        clean_msg = re.sub(r"^(?:message|msg|text|to)\s*", "", clean_msg, flags=re.I).strip()

                        res = platform_tools.launch_application("whatsapp")
                        if clean_msg and clean_msg.lower() not in {"to", "message", "msg", "a message"}:
                            resp_txt = f"💬 **Opening WhatsApp.** Who would you like to send *\"{clean_msg}\"* to?"
                            spoken = f"Opening WhatsApp. Who would you like to send {clean_msg} to?"
                        else:
                            resp_txt = "💬 **Opening WhatsApp.**"
                            spoken = "Opening WhatsApp now."
                        return AgentResponse(response_text=resp_txt, spoken_text=spoken, tool_calls=[res], provider_used="offline_rules", is_offline_fallback=True)

                    elif "youtube" in app_name or "yt" in app_name:
                        clean_q = re.sub(r"\b(youtube|yt|and|search|for|play|the|song|video|music)\b", " ", app_name, flags=re.I).strip()
                        if clean_q:
                            res = platform_tools.play_youtube_video(clean_q)
                        else:
                            res = platform_tools.open_youtube()
                        return AgentResponse(
                            response_text=res.output,
                            spoken_text=res.output,
                            tool_calls=[res],
                            provider_used="offline_rules",
                            is_offline_fallback=True
                        )
                    elif "instagram" in app_name or "insta" in app_name:
                        res = platform_tools.open_instagram_profile()
                        return AgentResponse(response_text=res.output, spoken_text="Opening Instagram.", tool_calls=[res], provider_used="offline_rules", is_offline_fallback=True)
                    elif "chrome" in app_name or "google" in app_name:
                        clean_q = re.sub(r"\b(chrome|google|and|search|for|open|browser)\b", " ", app_name, flags=re.I).strip()
                        if clean_q:
                            res = platform_tools.search_google_chrome(clean_q)
                        else:
                            res = platform_tools.launch_application("chrome")
                        return AgentResponse(
                            response_text=res.output,
                            spoken_text=res.output,
                            tool_calls=[res],
                            provider_used="offline_rules",
                            is_offline_fallback=True
                        )

                res = platform_tools.launch_application(app_name)
                spoken = f"Launching {app_name} now." if res.success else f"Could not find {app_name}."
                return AgentResponse(
                    response_text=res.output,
                    spoken_text=spoken,
                    tool_calls=[res],
                    provider_used="offline_rules",
                    is_offline_fallback=True
                )

        return None


class AgentEngine:
    """
    Unified Multi-Provider Agent with WhatsApp, Instagram, Chrome Search, and YouTube Function Calling.
    """

    SYSTEM_INSTRUCTION = (
        "You are an autonomous cross-platform Personal AI Assistant with dedicated native tools for "
        "Google Chrome Search, YouTube video playback, WhatsApp, and Instagram. "
        "Respect all user permissions and execute tools dynamically when asked. Confirm executed actions concisely."
    )

    def __init__(self):
        self.offline_engine = OfflinePatternEngine()
        self.conversation_history: List[Dict[str, Any]] = []

    def clear_history(self) -> None:
        self.conversation_history.clear()

    def process_query(self, user_input: str) -> AgentResponse:
        if not user_input or not user_input.strip():
            return AgentResponse("Please provide a prompt or speak a command.", "I am listening.")

        # 1. Instant Fast-Path: Evaluate deterministic local rules first for sub-millisecond execution!
        offline_res = self.offline_engine.evaluate(user_input)
        if offline_res:
            return offline_res

        provider = config.provider

        if provider == "gemini":
            api_key = config.gemini_api_key
            if api_key and genai:
                try:
                    return self._process_gemini(user_input, api_key)
                except Exception as e:
                    print(f"[AgentEngine] Gemini API call error: {e}. Falling back to offline matcher.")

        elif provider == "openai":
            api_key = config.openai_api_key
            if api_key and OpenAI:
                try:
                    return self._process_openai(user_input, api_key, is_ollama=False)
                except Exception as e:
                    print(f"[AgentEngine] OpenAI API call error: {e}. Falling back to offline matcher.")

        elif provider == "ollama":
            if OpenAI:
                try:
                    return self._process_openai(user_input, api_key="ollama", is_ollama=True)
                except Exception as e:
                    print(f"[AgentEngine] Ollama API call error: {e}. Falling back to offline matcher.")

        return self._offline_generic_response(user_input)

    def _offline_generic_response(self, user_input: str) -> AgentResponse:
        return AgentResponse(
            response_text=(
                f"🤖 **Offline Device Mode Active**\n\n"
                f"You can control Chrome search, YouTube, WhatsApp, and Instagram:\n"
                f"- **Chrome Search**: *'Open Chrome and search best laptops'*, *'Google latest sports news'*\n"
                f"- **YouTube**: *'Open YouTube and play Believer'*, *'Open YouTube'*\n"
                f"- **WhatsApp**: *'Open WhatsApp and send hi to Karan'*, *'Delete message hello sent to Karan'*\n"
                f"- **Instagram**: *'Open Instagram and play the reel'*, *'Send DM to user123: Hello'*\n\n"
                f"⚙️ *Configure permissions for each app feature in **Settings**.*"
            ),
            spoken_text="Offline mode active. You can ask me to search Chrome, play YouTube videos, or use WhatsApp and Instagram.",
            provider_used="offline_rules",
            is_offline_fallback=True
        )

    def _process_gemini(self, user_input: str, api_key: str) -> AgentResponse:
        client = genai.Client(api_key=api_key)
        model_name = config.get("gemini_model", "gemini-2.5-flash")
        openai_tools = platform_tools.get_openai_tools_schema()
        gemini_declarations = []

        for t in openai_tools:
            fn = t["function"]
            gemini_declarations.append(
                types.FunctionDeclaration(
                    name=fn["name"],
                    description=fn["description"],
                    parameters=fn.get("parameters")
                )
            )

        tools_config = [types.Tool(function_declarations=gemini_declarations)]
        gen_config = types.GenerateContentConfig(
            system_instruction=self.SYSTEM_INSTRUCTION,
            tools=tools_config,
            temperature=0.3
        )

        tool_results_list: List[ToolExecutionResult] = []
        contents: List[Any] = [user_input]

        for _ in range(3):
            response = client.models.generate_content(model=model_name, contents=contents, config=gen_config)
            if response.function_calls:
                function_call_parts = []
                for call in response.function_calls:
                    fn_name = call.name
                    fn_args = dict(call.args) if call.args else {}
                    exec_result = platform_tools.execute_tool(fn_name, fn_args)
                    tool_results_list.append(exec_result)
                    function_call_parts.append(
                        types.Part.from_function_response(name=fn_name, response={"result": exec_result.to_dict()})
                    )
                contents.append(response.candidates[0].content)
                contents.append(types.Content(parts=function_call_parts, role="tool"))
            else:
                resp_text = response.text or "Done."
                spoken = resp_text.split("\n")[0] if "\n" in resp_text else resp_text
                return AgentResponse(
                    response_text=resp_text,
                    spoken_text=spoken,
                    tool_calls=tool_results_list,
                    provider_used="gemini"
                )

        final_text = "\n\n".join([r.output for r in tool_results_list]) if tool_results_list else "Action completed."
        return AgentResponse(response_text=final_text, spoken_text="Tasks executed.", tool_calls=tool_results_list, provider_used="gemini")

    def _process_openai(self, user_input: str, api_key: str, is_ollama: bool = False) -> AgentResponse:
        base_url = config.ollama_base_url if is_ollama else None
        model_name = config.get("ollama_model", "llama3.2") if is_ollama else config.get("openai_model", "gpt-4o-mini")
        client = OpenAI(base_url=base_url, api_key=api_key)

        messages = [
            {"role": "system", "content": self.SYSTEM_INSTRUCTION},
            {"role": "user", "content": user_input}
        ]
        tools = platform_tools.get_openai_tools_schema()
        tool_results_list: List[ToolExecutionResult] = []

        for _ in range(3):
            completion = client.chat.completions.create(model=model_name, messages=messages, tools=tools, temperature=0.3)
            msg = completion.choices[0].message
            if msg.tool_calls:
                messages.append(msg)
                for tc in msg.tool_calls:
                    fn_name = tc.function.name
                    try:
                        fn_args = json.loads(tc.function.arguments)
                    except Exception:
                        fn_args = {}
                    res = platform_tools.execute_tool(fn_name, fn_args)
                    tool_results_list.append(res)
                    messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(res.to_dict())})
            else:
                resp_text = msg.content or "Action executed."
                spoken = resp_text.split("\n")[0] if "\n" in resp_text else resp_text
                return AgentResponse(response_text=resp_text, spoken_text=spoken, tool_calls=tool_results_list, provider_used="openai")

        return AgentResponse(response_text="Action completed.", spoken_text="Tasks executed.", tool_calls=tool_results_list, provider_used="openai")


agent_engine = AgentEngine()

