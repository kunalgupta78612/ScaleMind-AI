"""Cryptographically secure API key generation, hashing, and verification."""

import hashlib
import hmac
import secrets
from dataclasses import dataclass

from django.utils import timezone

KEY_PREFIX_TAG = "sm_"


@dataclass(frozen=True)
class GeneratedApiKey:
    raw_key: str
    prefix: str
    key_hash: str


def hash_api_key(raw_key: str) -> str:
    """Return a SHA-256 hex digest of a raw API key."""
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


def generate_api_key() -> GeneratedApiKey:
    """Generate a high-entropy API key with an identifiable prefix.

    Format: sm_<8-hex-chars>.<urlsafe-random-token>
    Only the prefix and SHA-256 hash are persisted in the database.
    """
    prefix = f"{KEY_PREFIX_TAG}{secrets.token_hex(4)}"
    secret_part = secrets.token_urlsafe(32)
    raw_key = f"{prefix}.{secret_part}"
    return GeneratedApiKey(
        raw_key=raw_key,
        prefix=prefix,
        key_hash=hash_api_key(raw_key),
    )


def verify_api_key(application, raw_key: str) -> bool:
    """Verify a raw API key against an application's stored hash in constant time."""
    if not raw_key or not application or not application.api_key_hash:
        return False
    if not application.is_active:
        return False
    candidate_hash = hash_api_key(raw_key)
    return hmac.compare_digest(application.api_key_hash, candidate_hash)


def assign_new_api_key(application, save: bool = True) -> str:
    """Generate a fresh API key, store only its prefix and hash, and return the raw key."""
    generated = generate_api_key()
    application.api_key_prefix = generated.prefix
    application.api_key_hash = generated.key_hash
    application.api_key_created_at = timezone.now()
    if save:
        application.save(update_fields=["api_key_prefix", "api_key_hash", "api_key_created_at", "updated_at"])
    return generated.raw_key
