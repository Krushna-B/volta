"""Verifiers — judge a design artifact. ERC today; SPICE/DRC later.

A verifier you can bypass is not a verifier: see `check_banned`, which keeps the
agent from hollowing out ERC by inventing parts.
"""

from .erc import BuildResult, check_banned, evaluate

__all__ = ["BuildResult", "check_banned", "evaluate"]
