class AgentError(Exception):
    """Base agent exception."""


class AgentTimeoutError(AgentError):
    """Agent execution timed out."""


class AgentRetryError(AgentError):
    """Agent failed after retry."""


class EmptyResultError(AgentError):
    """Agent returned no useful result."""


class CitationError(Exception):
    """Citation related errors."""


class OrphanCitationError(CitationError):
    """Citation marker missing from registry."""


class InvalidCitationError(CitationError):
    """Citation metadata incomplete."""