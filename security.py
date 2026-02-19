import os
from functools import wraps
from typing import Callable, Any

class SecurityGuard:
    def __init__(self):
        self.sandbox_mode = True
        self.allowed_paths = [
            os.path.abspath("."),  # Current project directory
            os.path.expanduser("~\\Downloads"), # User Downloads
            "G:\\" # Google Drive (common path)
        ]
        # Add common safe paths if they exist
        if os.path.exists("D:\\"):
            self.allowed_paths.append("D:\\")

    def set_sandbox_mode(self, enabled: bool):
        self.sandbox_mode = enabled
        return f"Sandbox mode set to: {self.sandbox_mode}"

    def validate_path(self, path: str) -> bool:
        """Checks if the path is within allowed directories."""
        abs_path = os.path.abspath(path)
        return any(abs_path.startswith(os.path.abspath(allowed)) for allowed in self.allowed_paths)

    def require_permission(self, func: Callable) -> Callable:
        """Decorator to enforce sandbox mode checks."""
        @wraps(func)
        def wrapper(*args, **kwargs):
            if self.sandbox_mode:
                # In sandbox mode, block potentially destructive actions
                # or require a specific 'confirm' flag (which we can't easily iterate via args here generically without valid inspection, 
                # so for now we block specific 'high risk' keywords in function names or actions)
                
                # Simple logic: If in sandbox mode, raise error for critical functions
                # For this implementation, we will assume the tool using this decorator IS destructive.
                return f"OPERATION BLOCKED: Sandbox Mode is ON. Disable it to run {func.__name__}."
            return func(*args, **kwargs)
        return wrapper

    def sanitize_text(self, text: str) -> str:
        """Basic sanitization to prevent HTML/JS injection in Anki cards."""
        # Anki uses HTML, so we need to be careful. 
        # We might want to allow some HTML (bold, italics) but strip scripts.
        # For now, we will just strip <script> tags crudely.
        return text.replace("<script", "&lt;script").replace("</script>", "&lt;/script&gt;")

# Global instance
guard = SecurityGuard()
