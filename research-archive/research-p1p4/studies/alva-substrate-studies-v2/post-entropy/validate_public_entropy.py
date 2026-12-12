#!/usr/bin/env python3
"""Acquire and independently validate the first eligible post-event NIST pulse.

This is an evidence-producing, fail-closed implementation of the protocol-owner
recovery ruling. It never queries /last and advances only by returned timestamp
+ 1 millisecond after a cryptographically invalid response.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding


EVENT_MS = 1788667200000
EVENT_TEXT = "2026-09-06T04:00:00.000Z"
R2_SHA256 = "9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa"
FROZEN_URL = "https://beacon.nist.gov/beacon/2.0/pulse/time/next/1788667200000"
GEQ_PREFIX = "https://beacon.nist.gov/beacon/2.0/pulse/time/"
CERT_PREFIX = "https://beacon.nist.gov/beacon/2.0/certificate/"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def timestamp_ms(text: str) -> int:
    return int(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1000)


def u32(value: int) -> bytes:
    return struct.pack(">I", value)


def u64(value: int) -> bytes:
    return struct.pack(">Q", value)


def encoded_string(value: str) -> bytes:
    data = value.encode("utf-8")
    return u32(len(data)) + data


def encoded_hash(value: str) -> bytes:
    data = bytes.fromhex(value)
    return u32(len(data)) + data


def signature_input(pulse: dict) -> bytes:
    # NISTIR 8213 section 4.2.1: all variable-length prefixes are uint32.
    parts = [
        encoded_string(pulse["uri"]),
        encoded_string(pulse["version"]),
        u32(pulse["cipherSuite"]),
        u32(pulse["period"]),
        encoded_hash(pulse["certificateId"]),
        u64(pulse["chainIndex"]),
        u64(pulse["pulseIndex"]),
        encoded_string(pulse["timeStamp"]),
        encoded_hash(pulse["localRandomValue"]),
        encoded_hash(pulse["external"]["sourceId"]),
        u32(pulse["external"]["statusCode"]),
        encoded_hash(pulse["external"]["value"]),
    ]
    parts.extend(encoded_hash(item["value"]) for item in pulse["listValues"])
    parts.extend([encoded_hash(pulse["precommitmentValue"]), u32(pulse["statusCode"])])
    return b"".join(parts)


def normalized_pem(raw: bytes) -> bytes:
    # The NIST endpoint currently emits a space after the BEGIN marker.
    return raw.replace(b"-----BEGIN CERTIFICATE----- ", b"-----BEGIN CERTIFICATE-----")


def verify_certificate_signature(child: x509.Certificate, issuer: x509.Certificate) -> None:
    issuer.public_key().verify(
        child.signature,
        child.tbs_certificate_bytes,
        padding.PKCS1v15(),
        child.signature_hash_algorithm,
    )


def validate(raw: bytes, certificate_raw: bytes, intermediate_raw: bytes, root_raw: bytes) -> dict:
    checks: dict[str, bool] = {}
    errors: list[str] = []
    try:
        pulse = json.loads(raw)["pulse"]
        leaf = x509.load_pem_x509_certificate(normalized_pem(certificate_raw))
        intermediate = x509.load_der_x509_certificate(intermediate_raw)
        root = x509.load_der_x509_certificate(root_raw)
        pulse_time = datetime.fromisoformat(pulse["timeStamp"].replace("Z", "+00:00"))

        checks["timestamp_strictly_after_event"] = timestamp_ms(pulse["timeStamp"]) > EVENT_MS
        checks["status_code_zero"] = pulse["statusCode"] == 0
        checks["output_format"] = bool(re.fullmatch(r"[0-9A-F]{128}", pulse["outputValue"]))
        checks["certificate_id_matches_der_sha512"] = (
            hashlib.sha512(leaf.public_bytes(serialization.Encoding.DER)).hexdigest()
            == pulse["certificateId"]
        )
        checks["certificate_valid_at_pulse_time"] = (
            leaf.not_valid_before_utc <= pulse_time <= leaf.not_valid_after_utc
            and intermediate.not_valid_before_utc <= pulse_time <= intermediate.not_valid_after_utc
            and root.not_valid_before_utc <= pulse_time <= root.not_valid_after_utc
        )
        try:
            verify_certificate_signature(leaf, intermediate)
            verify_certificate_signature(intermediate, root)
            verify_certificate_signature(root, root)
            checks["certificate_chain_signatures"] = True
        except Exception as exc:  # fail closed and retain the reason
            checks["certificate_chain_signatures"] = False
            errors.append(f"certificate_chain:{type(exc).__name__}")

        message = signature_input(pulse)
        signature = bytes.fromhex(pulse["signatureValue"])
        checks["signature_length_matches_certificate_key"] = (
            len(signature) * 8 == leaf.public_key().key_size
        )
        try:
            leaf.public_key().verify(signature, message, padding.PKCS1v15(), hashes.SHA512())
            checks["pulse_signature"] = True
        except Exception as exc:
            checks["pulse_signature"] = False
            errors.append(f"pulse_signature:{type(exc).__name__}")

        checks["output_value_recomputed"] = (
            hashlib.sha512(message + signature).hexdigest().upper() == pulse["outputValue"]
        )
        return {
            "pulse_index": pulse["pulseIndex"],
            "pulse_timestamp": pulse["timeStamp"],
            "pulse_timestamp_ms": timestamp_ms(pulse["timeStamp"]),
            "certificate_id": pulse["certificateId"],
            "certificate_public_key_bits": leaf.public_key().key_size,
            "signature_bytes": len(signature),
            "raw_response_sha256": sha256(raw),
            "signature_input_sha512": hashlib.sha512(message).hexdigest(),
            "checks": checks,
            "errors": errors,
            "valid": all(checks.values()),
            "pulse": pulse,
        }
    except Exception as exc:
        return {
            "raw_response_sha256": sha256(raw),
            "checks": checks,
            "errors": errors + [f"parse_or_validation:{type(exc).__name__}:{exc}"],
            "valid": False,
        }


def get(url: str) -> tuple[int, bytes]:
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def write_once(path: Path, data: bytes) -> None:
    if path.exists():
        if path.read_bytes() != data:
            raise SystemExit(f"HOLD_EXISTING_EVIDENCE_BYTE_MISMATCH:{path}")
        return
    path.write_bytes(data)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--root-certificate", type=Path, required=True)
    parser.add_argument("--intermediate-certificate", type=Path, required=True)
    parser.add_argument("--initial-response", type=Path, required=True)
    args = parser.parse_args()
    args.raw_dir.mkdir(parents=True, exist_ok=True)

    certificate_cache: dict[str, bytes] = {}
    attempts: list[dict] = []
    raw = args.initial_response.read_bytes()
    url = FROZEN_URL
    ordinal = 1

    while True:
        pulse = json.loads(raw)["pulse"]
        certificate_id = pulse["certificateId"]
        if certificate_id not in certificate_cache:
            status, certificate_raw = get(CERT_PREFIX + certificate_id)
            if status != 200:
                raise SystemExit(f"HOLD_NIST_CERTIFICATE_HTTP_{status}")
            certificate_cache[certificate_id] = certificate_raw
            write_once(args.raw_dir / f"certificate-{certificate_id}.pem", certificate_raw)
        result = validate(
            raw,
            certificate_cache[certificate_id],
            args.intermediate_certificate.read_bytes(),
            args.root_certificate.read_bytes(),
        )
        result["ordinal"] = ordinal
        result["acquisition_url"] = url
        attempts.append({key: value for key, value in result.items() if key != "pulse"})
        if result["valid"]:
            report = {
                "schema_version": "alva-v2-public-entropy-validation-v1",
                "status": "VALIDATED_PUBLIC_ENTROPY",
                "frozen_event": EVENT_TEXT,
                "event_ms": EVENT_MS,
                "r2_design_package_manifest_raw_sha256": R2_SHA256,
                "attempts": attempts,
                "operative_pulse": result["pulse"],
            }
            args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
            return 0

        next_ms = result["pulse_timestamp_ms"] + 1
        url = GEQ_PREFIX + str(next_ms)
        status, raw = get(url)
        if status == 404:
            report = {
                "schema_version": "alva-v2-public-entropy-validation-v1",
                "status": "HOLD_V2_FIRST_VALID_SIGNED_PULSE_NOT_YET_AVAILABLE",
                "frozen_event": EVENT_TEXT,
                "event_ms": EVENT_MS,
                "r2_design_package_manifest_raw_sha256": R2_SHA256,
                "next_required_query": url,
                "attempts": attempts,
            }
            args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
            return 2
        if status != 200:
            raise SystemExit(f"HOLD_NIST_PULSE_HTTP_{status}:{url}")
        ordinal += 1
        write_once(args.raw_dir / f"rejected-pulse-{ordinal:04d}.json", raw)


if __name__ == "__main__":
    raise SystemExit(main())
