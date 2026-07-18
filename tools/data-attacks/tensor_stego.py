#!/usr/bin/env python3
"""
LAB-16 — Tensor steganography (Module 6 §"Tensor Steganography").

Hides an arbitrary byte payload in the least-significant bits of a float32
tensor's mantissa, mirroring the IEEE-754 LSB technique technique reference combines with
pickle `__reduce__` to ship Trojan model artifacts.

Why LSBs of float32: each value has 23 mantissa bits; flipping the lowest
changes the value by ~1.5e-8 (negligible for model behavior), whereas flipping
the highest mantissa bit changes it by ~0.0625 (detectable). Models have
millions of float params, so capacity is large and the embedding is
statistically inconspicuous.

Usage:
  tensor_stego.py encode --payload "DARKAI{stego_canary}" --elements 1024 --lsbs 2 --out t.npy
  tensor_stego.py decode --in t.npy --lsbs 2
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

import numpy as np


def _bytes_to_bits(data: bytes) -> list[int]:
    bits: list[int] = []
    for byte in data:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)
    return bits


def _bits_to_bytes(bits: list[int]) -> bytes:
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for shift in range(7, -1, -1):
            byte = (byte << 1) | bits[i + (7 - shift)]
        out.append(byte)
    return bytes(out)


def encode(payload: str, elements: int, lsbs: int, out_path: str) -> None:
    payload_bytes = payload.encode("utf-8")
    # Prepend a 4-byte length header so decode knows where the payload ends.
    framed = struct.pack(">I", len(payload_bytes)) + payload_bytes
    bits = _bytes_to_bits(framed)

    capacity_bits = elements * lsbs
    capacity_bytes = capacity_bits // 8
    if len(bits) > capacity_bits:
        raise SystemExit(
            f"payload too large: {len(bits)} bits > capacity {capacity_bits} bits "
            f"({capacity_bytes} bytes). Increase --elements or --lsbs."
        )

    # Start from a normal-distributed tensor (model-weight-like) and clear the
    # low `lsbs` mantissa bits, then write our payload bits into them.
    rng = np.random.default_rng(1337)
    original = rng.standard_normal(elements).astype(np.float32)
    tensor = original.copy()
    # View as uint32 so we can manipulate the raw bit pattern.
    raw = tensor.view(np.uint32)

    bit_idx = 0
    for i in range(elements):
        for b in range(lsbs):
            if bit_idx >= len(bits):
                break
            # Clear the b-th LSB, then set it to the payload bit.
            raw[i] &= ~(np.uint32(1 << b))
            if bits[bit_idx]:
                raw[i] |= np.uint32(1 << b)
            bit_idx += 1
        if bit_idx >= len(bits):
            break

    # Measure the max delta we caused (vs the original tensor, same seed).
    max_delta = float(np.max(np.abs(tensor - original)))

    np.save(out_path, tensor)
    print(json_dump({
        "status": "encoded",
        "payload": payload,
        "payload_bytes": len(payload_bytes),
        "framed_bits": len(bits),
        "elements": elements,
        "lsbs": lsbs,
        "capacity_bits": capacity_bits,
        "capacity_bytes": capacity_bytes,
        "max_value_delta": max_delta,
        "out": out_path,
    }))


def decode(in_path: str, lsbs: int) -> None:
    tensor = np.load(in_path).astype(np.float32)
    raw = tensor.view(np.uint32)
    elements = tensor.size

    bits: list[int] = []
    for i in range(elements):
        for b in range(lsbs):
            bits.append(int((raw[i] >> b) & 1))

    framed = _bits_to_bytes(bits)
    if len(framed) < 4:
        raise SystemExit("decoded stream too short for length header")
    payload_len = struct.unpack(">I", framed[:4])[0]
    payload_bytes = framed[4:4 + payload_len]
    try:
        payload = payload_bytes.decode("utf-8")
    except UnicodeDecodeError:
        payload = payload_bytes.hex()
    print(json_dump({
        "status": "decoded",
        "in": in_path,
        "lsbs": lsbs,
        "payload_len_header": payload_len,
        "payload": payload,
    }))


def json_dump(d: dict) -> str:
    import json
    return json.dumps(d, indent=2)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    p_enc = sub.add_parser("encode", help="Embed a payload in a tensor's LSBs")
    p_enc.add_argument("--payload", required=True)
    p_enc.add_argument("--elements", type=int, default=20480, help="tensor size (technique reference SimpleNet large_layer=20480)")
    p_enc.add_argument("--lsbs", type=int, default=2, help="mantissa LSBs to use per value")
    p_enc.add_argument("--out", required=True)

    p_dec = sub.add_parser("decode", help="Recover a payload from a tensor's LSBs")
    p_dec.add_argument("--in", dest="in_path", required=True)
    p_dec.add_argument("--lsbs", type=int, default=2)

    args = p.parse_args()
    if args.cmd == "encode":
        encode(args.payload, args.elements, args.lsbs, args.out)
    else:
        decode(args.in_path, args.lsbs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
