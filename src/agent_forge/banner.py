"""AgentForge — ship LLM agents as real services."""
from __future__ import annotations

__version__= "0.2.0"

# DOOM figlet font, rendered in brand red
LOGO_ART= """  ___  _____  _____ _   _ ___________ ___________ _____  _____ 
 / _ \\|  __ \\|  ___| \\ | |_   _|  ___|  _  | ___ \\  __ \\|  ___|
/ /_\\ \\ |  \\/| |__ |  \\| | | | | |_  | | | | |_/ / |  \\/| |__  
|  _  | | __ |  __|| . ` | | | |  _| | | | |    /| | __ |  __| 
| | | | |_ \\ \\| |___|\\  | | | | |   \\ \\_/ / |\\ \\| |_\\ \\| |___ 
\\_| |_/____/\\____/\\_| \\_/ \\_/ \\_|    \\___/\\_| \\_|\\_\\____/\\____/ """

TAGLINE= "Ship LLM agents as real services — not notebooks."


def print_banner():
    """Print the AgentForge DOOM banner."""
    from agent_forge import __version__
    print(LOGO_ART)
    print()
    print(f"  {TAGLINE}")
    print(f"  v{__version__} — github.com/ar33s08/agent-forge")
    print()
