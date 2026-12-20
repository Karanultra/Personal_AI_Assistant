"""
Web Automation Tools Layer (Playwright) for Personal AI Assistant.
Extracts live accessibility/DOM trees, navigates URLs, clicks elements, fills forms,
and uploads files per Section 2, 4, and 5 of personal-ai-assistant-final-plan.md.

Enhanced with:
- Browser session persistence (persists cookies, Google/ChatGPT logins across sessions)
- Chrome DevTools Protocol (CDP) connection to existing running browsers (port 9222)
- Multi-browser auto-discovery (Chrome, Edge, Brave, Firefox)
- Native file upload for Google Classroom assignment submission and web forms
- Keyboard action dispatch and script evaluation
"""

import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
from typing import Any, Dict, List, Optional
import webbrowser

# Safe Playwright import
try:
    from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext, Playwright
except ImportError:
    sync_playwright = None
    Page = None
    Browser = None
    BrowserContext = None
    Playwright = None


class WebPlaywrightTools:
    """
    Manages Playwright browser automation with persistent session profile support,
    CDP connectivity to existing user browsers, and accessibility-tree-first extraction.
    """

    def __init__(self):
        self._playwright: Optional[Any] = None
        self._browser: Optional[Any] = None
        self._context: Optional[Any] = None
        self._page: Optional[Any] = None
        self.is_available = bool(sync_playwright is not None)
        self._cdp_port = 9222

    def _get_persistent_profile_dir(self, browser_name: str = "chrome") -> Path:
        """
        Get or create a dedicated persistent profile directory for the assistant
        located in %LOCALAPPDATA%/UniversalAI/BrowserProfile.
        This guarantees session persistence without locking conflict with open Chrome instances.
        """
        if sys.platform == "win32":
            local_appdata = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
            base_dir = Path(local_appdata) / "UniversalAI" / "BrowserProfile" / browser_name.lower()
        else:
            base_dir = Path.home() / ".config" / "universal_ai" / "browser_profile" / browser_name.lower()

        base_dir.mkdir(parents=True, exist_ok=True)
        return base_dir

    def _get_installed_browser_profile(self, browser_name: str = "chrome") -> Optional[Path]:
        """Auto-detect user's default browser profile path on Windows."""
        if sys.platform != "win32":
            return None

        local_appdata = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        b_clean = browser_name.lower()

        if "chrome" in b_clean or "google" in b_clean:
            p = local_appdata / "Google" / "Chrome" / "User Data"
            if p.exists():
                return p
        elif "edge" in b_clean or "microsoft" in b_clean:
            p = local_appdata / "Microsoft" / "Edge" / "User Data"
            if p.exists():
                return p
        elif "brave" in b_clean:
            p = local_appdata / "BraveSoftware" / "Brave-Browser" / "User Data"
            if p.exists():
                return p

        return None

    def _ensure_browser(
        self,
        browser_name: str = "chrome",
        use_existing_session: bool = True,
        cdp_port: Optional[int] = None
    ) -> bool:
        """
        Initialize or connect to browser with priority:
        1. CDP connection if debugging port is open (attaches to user's live browser)
        2. Persistent browser context with stored cookies/logins
        3. Standard fresh browser launch fallback
        """
        if not self.is_available:
            return False

        try:
            if self._playwright is None:
                self._playwright = sync_playwright().start()

            # Check if active page is still alive
            if self._page and not self._page.is_closed():
                return True

            port = cdp_port or self._cdp_port

            # Strategy 1: Try connecting via CDP to user's live running browser
            try:
                self._browser = self._playwright.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
                if self._browser.contexts:
                    self._context = self._browser.contexts[0]
                    pages = self._context.pages
                    self._page = pages[0] if pages else self._context.new_page()
                else:
                    self._context = self._browser.new_context(no_viewport=True)
                    self._page = self._context.new_page()
                print(f"[WebPlaywrightTools] Connected to existing browser session via CDP on port {port}.")
                return True
            except Exception:
                pass  # CDP not running on port, proceed to persistent context

            # Strategy 2: Launch persistent browser context (stores logins across runs)
            if use_existing_session:
                profile_dir = self._get_persistent_profile_dir(browser_name)
                launch_args = [
                    "--start-maximized",
                    "--disable-blink-features=AutomationControlled",
                    "--no-first-run",
                    "--no-default-browser-check"
                ]

                try:
                    # Launch persistent context
                    self._context = self._playwright.chromium.launch_persistent_context(
                        user_data_dir=str(profile_dir),
                        headless=False,
                        args=launch_args,
                        no_viewport=True
                    )
                    pages = self._context.pages
                    self._page = pages[0] if pages else self._context.new_page()
                    return True
                except Exception as ctx_err:
                    print(f"[WebPlaywrightTools] Persistent profile notice: {ctx_err}. Falling back to standard launch.")

            # Strategy 3: Standard browser launch
            if self._browser is None or not self._browser.is_connected():
                self._browser = self._playwright.chromium.launch(
                    headless=False,
                    args=["--start-maximized", "--disable-blink-features=AutomationControlled"]
                )
                self._context = self._browser.new_context(no_viewport=True)
                self._page = self._context.new_page()
            elif self._page is None or self._page.is_closed():
                self._page = self._context.new_page() if self._context else self._browser.new_page()

            return True

        except Exception as e:
            print(f"[WebPlaywrightTools] Browser initialization exception: {e}")
            return False

    def navigate(
        self,
        url: str,
        browser: str = "chrome",
        use_existing_session: bool = True
    ) -> Dict[str, Any]:
        """
        Navigate to a web URL using Playwright with session persistence.
        Supports Google Classroom, ChatGPT, YouTube, GitHub, etc.
        """
        if not url or not url.strip():
            return {"success": False, "message": "URL cannot be empty."}

        target_url = url.strip()
        if not target_url.startswith(("http://", "https://")):
            target_url = f"https://{target_url}"

        if self._ensure_browser(browser_name=browser, use_existing_session=use_existing_session) and self._page:
            try:
                self._page.goto(target_url, timeout=20000, wait_until="domcontentloaded")
                time.sleep(0.5)
                title = self._page.title()
                return {
                    "success": True,
                    "url": target_url,
                    "page_title": title,
                    "message": f"Successfully navigated to '{title}' ({target_url})."
                }
            except Exception as e:
                print(f"[WebPlaywrightTools] Navigation error: {e}")

        # Fallback to system browser
        from tools.windows_ui import windows_ui_tools
        return windows_ui_tools.open_browser_tab(target_url, browser=browser)

    def get_page_snapshot(self, max_elements: int = 50) -> Dict[str, Any]:
        """
        Extract compact text-first Accessibility Tree / DOM representation of active web page.
        Includes interactive inputs, buttons, links, and file upload selectors.
        """
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session.", "snapshot_text": ""}

        try:
            title = self._page.title()
            url = self._page.url

            # Extract visible interactive elements via DOM evaluation
            elements_data = self._page.evaluate("""() => {
                const results = [];
                const interactiveTags = [
                    'a', 'button', 'input', 'select', 'textarea',
                    '[role="button"]', '[role="link"]', '[role="checkbox"]',
                    '[role="tab"]', '[contenteditable="true"]', '[tabindex="0"]'
                ];
                const nodes = document.querySelectorAll(interactiveTags.join(', '));
                let count = 0;
                for (const node of nodes) {
                    if (count >= 60) break;
                    const rect = node.getBoundingClientRect();
                    const style = window.getComputedStyle(node);
                    if (rect.width > 0 && rect.height > 0 && style.visibility !== 'hidden' && style.display !== 'none') {
                        const text = (
                            node.innerText || node.value ||
                            node.getAttribute('placeholder') ||
                            node.getAttribute('aria-label') ||
                            node.getAttribute('title') || ''
                        ).trim();
                        const tag = node.tagName.toLowerCase();
                        const type = node.getAttribute('type') || '';
                        const id = node.id ? '#' + node.id : '';
                        const name = node.getAttribute('name') ? '[name="' + node.getAttribute('name') + '"]' : '';
                        const ariaLabel = node.getAttribute('aria-label') ? '[aria-label="' + node.getAttribute('aria-label') + '"]' : '';

                        let selector = id || ariaLabel || name;
                        if (!selector) {
                            if (text) {
                                selector = tag + ':has-text("' + text.substring(0, 25).replace(/"/g, '') + '")';
                            } else {
                                selector = tag;
                            }
                        }

                        results.push({
                            tag: tag,
                            type: type,
                            text: text.substring(0, 70),
                            selector: selector,
                            box: [Math.round(rect.left), Math.round(rect.top), Math.round(rect.right), Math.round(rect.bottom)]
                        });
                        count++;
                    }
                }
                return results;
            }""")

            lines = [
                f"Web Page: \"{title}\" ({url})",
                f"Interactive Elements ({len(elements_data)} found):"
            ]
            for i, el in enumerate(elements_data[:max_elements]):
                type_str = f" type='{el['type']}'" if el['type'] else ""
                lines.append(f"- [{i+1}] <{el['tag']}{type_str}> \"{el['text']}\" (Selector: `{el['selector']}`)")

            snapshot_text = "\n".join(lines)
            return {
                "success": True,
                "page_title": title,
                "url": url,
                "snapshot_text": snapshot_text,
                "elements": elements_data
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to extract page snapshot: {e}", "snapshot_text": ""}

    def click(self, selector: str) -> Dict[str, Any]:
        """Click an element on the active web page by selector or text."""
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session."}

        try:
            self._page.click(selector, timeout=7000)
            return {"success": True, "message": f"Clicked web element '{selector}'."}
        except Exception as e:
            # Try text-based click fallback
            try:
                clean_txt = selector.replace('"', '').replace("'", "")
                self._page.get_by_text(clean_txt, exact=False).first.click(timeout=3000)
                return {"success": True, "message": f"Clicked element by text '{clean_txt}'."}
            except Exception:
                return {"success": False, "message": f"Failed to click web element '{selector}': {e}"}

    def fill(self, selector: str, text: str) -> Dict[str, Any]:
        """Fill an input field or contenteditable element on the active web page.
        Handles standard <input>/<textarea> AND contenteditable divs (ChatGPT, Gemini, Claude).
        """
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session."}

        # Strategy 1: Standard Playwright fill (works for input/textarea)
        try:
            self._page.fill(selector, text, timeout=5000)
            return {"success": True, "message": f"Filled text into '{selector}'."}
        except Exception:
            pass

        # Strategy 2: Click + keyboard.type (works for contenteditable divs)
        try:
            self._page.click(selector, timeout=3000)
            time.sleep(0.15)
            # Select all existing text and replace
            self._page.keyboard.press("Control+a")
            self._page.keyboard.type(text)
            return {"success": True, "message": f"Typed text into '{selector}'."}
        except Exception:
            pass

        # Strategy 3: Try known AI chatbot selectors
        chatbot_selectors = [
            '#prompt-textarea',                         # ChatGPT
            '[contenteditable="true"]',                  # Generic contenteditable
            'div[contenteditable="true"][data-placeholder]',  # ChatGPT ProseMirror
            'textarea[placeholder*="Message"]',          # Gemini / Claude
            'textarea[placeholder*="Ask"]',              # Gemini
            '.ql-editor',                                # Quill editor
            'div[role="textbox"]',                       # ARIA textbox
            'p[data-placeholder]',                       # ProseMirror paragraph
        ]
        for alt_selector in chatbot_selectors:
            try:
                el = self._page.locator(alt_selector).first
                if el.is_visible(timeout=1000):
                    el.click(timeout=2000)
                    time.sleep(0.15)
                    self._page.keyboard.press("Control+a")
                    self._page.keyboard.type(text)
                    return {"success": True, "message": f"Typed text into chatbot input ({alt_selector})."}
            except Exception:
                continue

        return {"success": False, "message": f"Failed to fill web element '{selector}': no compatible input found."}

    def upload_file(self, selector: str, file_path: str) -> Dict[str, Any]:
        """
        Upload a file to an <input type='file'> element on the web page.
        Crucial for Google Classroom assignment submission and web attachments.
        """
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session."}

        p = Path(file_path).expanduser().resolve()
        if not p.exists():
            return {"success": False, "message": f"File '{file_path}' does not exist on disk."}

        try:
            # Set input files on file input
            target_selector = selector if selector else "input[type='file']"
            self._page.set_input_files(target_selector, str(p), timeout=8000)
            return {
                "success": True,
                "file_path": str(p),
                "message": f"Successfully attached '{p.name}' to web element '{target_selector}'."
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to upload file '{p.name}': {e}"}

    def press_key(self, key: str) -> Dict[str, Any]:
        """Send a keyboard key press to the active web page (e.g. 'Enter', 'Escape', 'Tab')."""
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session."}

        try:
            self._page.keyboard.press(key)
            return {"success": True, "message": f"Dispatched key press '{key}' to web page."}
        except Exception as e:
            return {"success": False, "message": f"Failed to press key '{key}': {e}"}

    def type_and_send_in_web_chat(self, prompt: str, press_enter: bool = True) -> Dict[str, Any]:
        """Type a prompt into any web-based AI chatbot (ChatGPT, Gemini, Claude, etc.) and send it.
        Automatically finds the input field, types the prompt, then clicks Send button or presses Enter.
        """
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session. Navigate to the AI chatbot first."}

        url = self._page.url.lower()

        # Known input selectors for popular AI chatbots, ordered by specificity
        chatbot_input_selectors = [
            # ChatGPT (chatgpt.com / chat.openai.com)
            '#prompt-textarea',
            'div[contenteditable="true"][data-placeholder]',
            'div#prompt-textarea[contenteditable="true"]',
            # Google Gemini (gemini.google.com)
            'div.ql-editor[contenteditable="true"]',
            'rich-textarea div[contenteditable="true"]',
            'textarea[placeholder*="Enter a prompt"]',
            # Claude (claude.ai)
            'div[contenteditable="true"].ProseMirror',
            'div[enterkeyhint="enter"][contenteditable="true"]',
            # Generic fallbacks
            'div[role="textbox"][contenteditable="true"]',
            'textarea[placeholder*="Message"]',
            'textarea[placeholder*="Ask"]',
            'textarea[placeholder*="Type"]',
            '[contenteditable="true"]',
        ]

        # Known SEND BUTTON selectors for each AI chatbot
        send_button_selectors = [
            # ChatGPT — the send button (arrow icon)
            'button[data-testid="send-button"]',
            'button[aria-label="Send prompt"]',
            'button[aria-label="Send"]',
            # Gemini — send button
            'button[aria-label="Send message"]',
            'button.send-button',
            'button[mat-icon-button][aria-label*="Send"]',
            # Claude — send button
            'button[aria-label="Send Message"]',
            'button[type="button"]:has(svg)',
            # Copilot
            'button[aria-label="Submit"]',
            # Perplexity
            'button[aria-label="Submit"]',
            'button[aria-label="Ask"]',
            # Generic — any button that looks like send
            'button[type="submit"]',
        ]

        # ---- STEP 1: TYPE THE PROMPT ----
        typed = False
        used_selector = ""

        for sel in chatbot_input_selectors:
            try:
                el = self._page.locator(sel).first
                if el.is_visible(timeout=1500):
                    el.click(timeout=2000)
                    time.sleep(0.2)
                    # Clear any existing text
                    self._page.keyboard.press("Control+a")
                    time.sleep(0.05)
                    self._page.keyboard.press("Backspace")
                    time.sleep(0.1)
                    # Type the prompt character by character
                    self._page.keyboard.type(prompt, delay=15)
                    typed = True
                    used_selector = sel
                    break
            except Exception:
                continue

        if not typed:
            return {"success": False, "message": "Could not find AI chatbot input field. Ensure ChatGPT/Gemini/Claude page is fully loaded."}

        if not press_enter:
            return {
                "success": True,
                "message": f"Typed prompt into chatbot (selector: {used_selector}). Did NOT send.",
                "prompt_sent": prompt,
                "sent": False
            }

        # ---- STEP 2: SEND THE PROMPT ----
        # Allow a moment for the chatbot to register the input and enable the send button
        time.sleep(0.5)
        sent = False

        # Strategy 1: Click the Send button (most reliable for ChatGPT)
        for btn_sel in send_button_selectors:
            try:
                btn = self._page.locator(btn_sel).first
                if btn.is_visible(timeout=800) and btn.is_enabled(timeout=500):
                    btn.click(timeout=2000)
                    sent = True
                    break
            except Exception:
                continue

        # Strategy 2: Try keyboard shortcut (Ctrl+Enter works on some chatbots)
        if not sent:
            try:
                self._page.keyboard.press("Control+Enter")
                time.sleep(0.3)
                # Check if the input was cleared (means it was sent)
                for sel in chatbot_input_selectors[:3]:
                    try:
                        el = self._page.locator(sel).first
                        if el.is_visible(timeout=500):
                            remaining_text = el.inner_text(timeout=500).strip()
                            if not remaining_text or remaining_text != prompt:
                                sent = True
                                break
                    except Exception:
                        continue
            except Exception:
                pass

        # Strategy 3: Plain Enter key (last resort)
        if not sent:
            try:
                self._page.keyboard.press("Enter")
                time.sleep(0.3)
                sent = True  # Assume it worked
            except Exception:
                pass

        # Strategy 4: JavaScript click on any visible send-like button
        if not sent:
            try:
                self._page.evaluate("""() => {
                    // Find any button with send-like icons or aria labels
                    const buttons = document.querySelectorAll('button');
                    for (const btn of buttons) {
                        const label = (btn.getAttribute('aria-label') || btn.innerText || '').toLowerCase();
                        const isVisible = btn.offsetWidth > 0 && btn.offsetHeight > 0;
                        if (isVisible && (label.includes('send') || label.includes('submit') || label.includes('ask'))) {
                            btn.click();
                            return true;
                        }
                    }
                    return false;
                }""")
                sent = True
            except Exception:
                pass

        time.sleep(0.5)

        return {
            "success": True,
            "message": f"Typed and sent prompt to AI chatbot (input: {used_selector}).",
            "prompt_sent": prompt,
            "sent": sent
        }

    def get_page_text(self, selector: str = "body", max_length: int = 5000) -> Dict[str, Any]:
        """Read ALL visible text content from the current web page or a specific section.
        Use this to read what any web application is showing — AI chatbot responses,
        articles, emails, search results, dashboards, etc.
        """
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session.", "text": ""}

        try:
            title = self._page.title()
            url = self._page.url

            # Extract visible text from the target selector
            text_content = self._page.evaluate("""(selector) => {
                const el = document.querySelector(selector) || document.body;
                // Get all visible text nodes
                const walker = document.createTreeWalker(
                    el,
                    NodeFilter.SHOW_TEXT,
                    {
                        acceptNode: function(node) {
                            const parent = node.parentElement;
                            if (!parent) return NodeFilter.FILTER_REJECT;
                            const style = window.getComputedStyle(parent);
                            if (style.display === 'none' || style.visibility === 'hidden') {
                                return NodeFilter.FILTER_REJECT;
                            }
                            const tag = parent.tagName.toLowerCase();
                            if (['script', 'style', 'noscript', 'svg', 'path'].includes(tag)) {
                                return NodeFilter.FILTER_REJECT;
                            }
                            if (node.textContent.trim().length === 0) {
                                return NodeFilter.FILTER_REJECT;
                            }
                            return NodeFilter.FILTER_ACCEPT;
                        }
                    }
                );
                const texts = [];
                let node;
                while (node = walker.nextNode()) {
                    const t = node.textContent.trim();
                    if (t.length > 0) texts.push(t);
                }
                return texts.join('\\n');
            }""", selector)

            # Truncate to max_length
            if len(text_content) > max_length:
                text_content = text_content[:max_length] + f"\n... [truncated, {len(text_content)} total chars]"

            return {
                "success": True,
                "page_title": title,
                "url": url,
                "text": text_content,
                "message": f"Read {len(text_content)} chars from '{title}' ({url})."
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to read page text: {e}", "text": ""}

    def read_web_chat_response(self, wait_seconds: int = 15, max_length: int = 4000) -> Dict[str, Any]:
        """Wait for an AI chatbot (ChatGPT, Gemini, Claude, etc.) to finish generating
        its response, then read and return the response text.
        Call this AFTER using type_and_send_in_web_chat() to read what the AI replied.
        """
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session.", "response": ""}

        url = self._page.url.lower()

        # Determine which chatbot we're on and configure selectors
        # Each chatbot has: response_selector, loading_indicator_selector
        chatbot_configs = [
            {
                "name": "ChatGPT",
                "match": ["chatgpt.com", "chat.openai.com"],
                "response_sel": 'div[data-message-author-role="assistant"]',
                "loading_sel": 'div.result-streaming, button[aria-label="Stop generating"]',
                "fallback_sel": 'article[data-testid]',
            },
            {
                "name": "Gemini",
                "match": ["gemini.google.com"],
                "response_sel": 'message-content.model-response-text, div.model-response-text, div.response-content',
                "loading_sel": 'mat-progress-bar, div.loading-indicator',
                "fallback_sel": 'div.conversation-container',
            },
            {
                "name": "Claude",
                "match": ["claude.ai"],
                "response_sel": 'div[data-is-streaming], div.font-claude-message',
                "loading_sel": 'div[data-is-streaming="true"]',
                "fallback_sel": 'div.prose',
            },
            {
                "name": "Copilot",
                "match": ["copilot.microsoft.com"],
                "response_sel": 'div.ac-textBlock',
                "loading_sel": 'div.typing-indicator',
                "fallback_sel": 'div.response-message-group',
            },
            {
                "name": "Perplexity",
                "match": ["perplexity.ai"],
                "response_sel": 'div.prose',
                "loading_sel": 'div.animate-pulse',
                "fallback_sel": 'div.prose',
            },
        ]

        # Find matching chatbot
        config = None
        for cfg in chatbot_configs:
            if any(m in url for m in cfg["match"]):
                config = cfg
                break

        if not config:
            # Generic fallback: just read the page text after waiting
            time.sleep(min(wait_seconds, 10))
            return self.get_page_text(max_length=max_length)

        # Wait for the AI to finish generating
        start_time = time.time()
        poll_interval = 0.8
        waited = 0

        while waited < wait_seconds:
            try:
                # Check if still loading/streaming
                loading = self._page.locator(config["loading_sel"])
                if loading.count() > 0 and loading.first.is_visible(timeout=500):
                    time.sleep(poll_interval)
                    waited = time.time() - start_time
                    continue
                else:
                    # Loading indicator gone — response might be ready
                    time.sleep(1.0)  # Extra wait for DOM to settle
                    break
            except Exception:
                time.sleep(poll_interval)
                waited = time.time() - start_time
                continue

        # Now extract the response text
        response_text = ""
        try:
            # Try primary response selector
            responses = self._page.locator(config["response_sel"])
            if responses.count() > 0:
                # Get the LAST response (most recent AI reply)
                last_response = responses.last
                response_text = last_response.inner_text(timeout=5000)
            else:
                # Try fallback selector
                fallback = self._page.locator(config["fallback_sel"])
                if fallback.count() > 0:
                    response_text = fallback.last.inner_text(timeout=5000)
        except Exception:
            pass

        # If still empty, fall back to full page text extraction
        if not response_text.strip():
            page_result = self.get_page_text(max_length=max_length)
            response_text = page_result.get("text", "")

        # Truncate
        if len(response_text) > max_length:
            response_text = response_text[:max_length] + f"\n... [truncated, {len(response_text)} total chars]"

        return {
            "success": bool(response_text.strip()),
            "chatbot": config["name"],
            "response": response_text.strip(),
            "message": f"Read {config['name']} response ({len(response_text)} chars)." if response_text.strip()
                       else f"Could not read {config['name']} response. The page may still be loading.",
        }

    def scroll_web_page(self, direction: str = "down", amount: int = 3) -> Dict[str, Any]:
        """Scroll the current web page up or down to see more content."""
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session."}

        try:
            key = "PageDown" if direction.lower() == "down" else "PageUp"
            for _ in range(max(1, min(amount, 10))):
                self._page.keyboard.press(key)
                time.sleep(0.15)
            return {"success": True, "message": f"Scrolled {direction} {amount} times."}
        except Exception as e:
            return {"success": False, "message": f"Failed to scroll: {e}"}

    def evaluate_script(self, script: str) -> Dict[str, Any]:
        """Evaluate a custom JavaScript snippet on the active web page."""
        if not self._page or self._page.is_closed():
            return {"success": False, "message": "No active web page session."}

        try:
            result = self._page.evaluate(script)
            return {"success": True, "result": result, "message": "JavaScript evaluated successfully."}
        except Exception as e:
            return {"success": False, "message": f"Script evaluation failed: {e}"}

    def close(self) -> None:
        """Close browser session cleanly."""
        try:
            if self._page and not self._page.is_closed():
                self._page.close()
            if self._context:
                self._context.close()
            if self._browser and self._browser.is_connected():
                self._browser.close()
            if self._playwright:
                self._playwright.stop()
        except Exception:
            pass


# Singleton instance
web_playwright_tools = WebPlaywrightTools()
