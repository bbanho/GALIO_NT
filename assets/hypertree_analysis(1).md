# Galio Project Analysis

## Overview
The Galio project is designed as a context-aware AI assistant deeply integrated with the Hyprland window manager. It employs a client-server architecture to provide a powerful, extensible, and system-agnostic agent.

## Client-Side Analysis (`client/core/0_main_entrypoint.sh`)
*   **Purpose:** Acts as the local desktop entry point, capturing clipboard content and sending it to the Galio server API. It then receives the server's response and copies it back to the clipboard, providing desktop notifications.
*   **Dependencies:** Relies on standard Linux/Wayland utilities: `wl-paste`, `wl-copy`, `notify-send`, `curl`, `jq`.
*   **Context Capture:** Currently limited to clipboard content.
*   **Interaction:** Executes locally, directly interacting with the Wayland clipboard and notification system.
*   **Keybinding:** Previously bound to `$mainMod, C` (now `$mainMod CTRL ALT, C` after recent changes).

## Server-Side Analysis (`server/src/daemon.py`)
*   **Architecture:** FastAPI application with a single `/v1/execute` endpoint.
*   **LLM Interaction:** Currently uses a *placeholder* `get_llm_response` function. This function simulates an LLM by returning a hardcoded tool call (`ls -la`) for "list files" prompts, or a simple text response otherwise. This is the designated integration point for a real LLM API.
*   **Tool Orchestration:** Implements a `run_shell_command` tool that executes arbitrary shell commands via `subprocess.run`. The server is designed to parse LLM output as `ToolCall` objects and execute the corresponding registered tools.
*   **Extensibility:** Explicitly designed to integrate with "other Docker containers (MCPs)" for tool implementations, indicating a clear path for expanding capabilities and potentially integrating with Multi-Agent Systems.
*   **Desktop Data Access:** The server itself does not directly access desktop data. It processes the `prompt` received from the client and orchestrates tools based on LLM output.

## Integration of "Other Sources of Desktop Data"
The current architecture supports expansion to include more desktop context:
1.  **Client-side Context Capture:** New or modified client scripts would capture additional context (e.g., screenshots, active window title, selected text, file contents).
2.  **Enriched Server API:** The `CommandRequest` model and `/v1/execute` endpoint on the server would be extended to accept this richer context (e.g., `screenshot_base64`, `active_window_title`).
3.  **LLM Utilization:** The integrated LLM would use this additional context to generate more informed responses or tool calls.
4.  **New Server Tools:** Expand `AVAILABLE_TOOLS` on the server to process or interact with the new context (e.g., OCR for screenshots, summarization tools).

## Containerization Strategy (Addressing User's Preferences)
The Galio architecture is well-suited for containerization, aligning with the user's preference for secure, sandboxed execution using Flatpak/portals.

*   **Galio Server:**
    *   **Recommendation:** Run in a **Docker container**. This is a standard and robust approach for FastAPI applications, providing dependency isolation, consistent environments, and scalability. It also aligns with the "MCPs" concept.
*   **Galio Client & Desktop Tools:**
    *   **Recommendation:** Package the Galio client (`0_main_entrypoint.sh`) and any new desktop context-capturing scripts as a **Flatpak application**.
    *   **Benefits:** This directly addresses the user's desire for Flatpak, XDG Portals, and `Flatseal` for managing secure and explicit permissions for desktop interactions (clipboard, notifications, screenshots, file access).

## Consolidated Plan Forward

1.  **Finalize Documentation:** Ensure this analysis is part of the project's documentation.
2.  **Develop Flatpak for Client:**
    *   Create a Flatpak manifest for the Galio client.
    *   Integrate existing client scripts (`0_main_entrypoint.sh`) and develop new ones for advanced context capture (screenshots, active window info) using XDG Portals.
    *   Ensure `Flatseal` can manage its permissions effectively.
3.  **Develop Docker Container for Server:**
    *   Create a Dockerfile for the Galio server.
    *   Integrate a real LLM API (e.g., OpenAI, local LLM via API).
    *   Update the server API (`CommandRequest`) to accept richer context from the Flatpak client.
    *   Expand `AVAILABLE_TOOLS` on the server as needed.
4.  **Unify Hyprland Keybindings:**
    *   Design a coherent keybinding scheme that triggers the Flatpak client with different context-capture modes (e.g., `mod+c` for clipboard, `mod+shift+c` for screenshot, `mod+alt+c` for active window info).
    *   Ensure these keybindings are clearly documented.

This plan leverages the existing Galio architecture, addresses the user's security and desktop integration concerns, and provides a clear, modular path for future development.