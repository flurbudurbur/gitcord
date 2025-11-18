"""Webhook signature validation."""
import hmac
import hashlib
import logging

logger = logging.getLogger(__name__)


def validate_github_signature(payload: bytes, signature_header: str, secret: str) -> bool:
    """
    Validate GitHub webhook signature.

    Args:
        payload: Raw request body bytes
        signature_header: Value of X-Hub-Signature-256 header
        secret: Webhook secret

    Returns:
        True if signature is valid, False otherwise
    """
    if not signature_header or not signature_header.startswith("sha256="):
        return False

    # Extract signature from header
    expected_signature = signature_header.split("=")[1]

    # Compute HMAC
    mac = hmac.new(secret.encode(), msg=payload, digestmod=hashlib.sha256)
    computed_signature = mac.hexdigest()

    # Compare signatures (constant time comparison)
    return hmac.compare_digest(computed_signature, expected_signature)
