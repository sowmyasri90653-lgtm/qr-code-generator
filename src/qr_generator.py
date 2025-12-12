#!/usr/bin/env python3
"""
qr_generator.py

Simple CLI QR Code generator.

Features:
- Generate a single QR from text/URL
- Batch mode: supply a text file with one value per line (optionally "filename|data")
- Configure box size, border, error correction, colors
- Saves PNG files (filename.png)
"""
import argparse
import os
from typing import Tuple, Optional
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image

ERROR_MAP = {
    "L": ERROR_CORRECT_L,
    "M": ERROR_CORRECT_M,
    "Q": ERROR_CORRECT_Q,
    "H": ERROR_CORRECT_H,
}


def make_qr(data: str,
            output_path: str,
            box_size: int = 10,
            border: int = 4,
            error: str = "M",
            fill_color: str = "black",
            back_color: str = "white",
            version: Optional[int] = None) -> str:
    """
    Generate a QR code PNG and save to output_path.
    Returns the path to the saved file.
    """
    err = ERROR_MAP.get(error.upper(), ERROR_CORRECT_M)
    qr = qrcode.QRCode(
        version=version,  # None -> automatic sizing
        error_correction=err,
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img: Image.Image = qr.make_image(fill_color=fill_color, back_color=back_color)
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    img.save(output_path)
    return output_path


def parse_batch_line(line: str) -> Tuple[str, str]:
    """
    Parse a batch line.
    Supported formats:
      - data only -> generate a filename automatically (qr_1.png style)
      - filename|data -> use provided filename (no extension necessary)
    Returns (filename, data)
    """
    line = line.strip()
    if not line:
        return "", ""
    if "|" in line:
        name, data = line.split("|", 1)
        name = name.strip()
        data = data.strip()
        return name, data
    # else only data
    return "", line


def run_single(args):
    data = args.data
    out = args.output or "output_images/qr.png"
    if os.path.isdir(out):
        # if output is a directory, create default filename
        out = os.path.join(out, "qr.png")
    if not out.lower().endswith(".png"):
        out = out + ".png"
    saved = make_qr(data,
                    out,
                    box_size=args.box_size,
                    border=args.border,
                    error=args.error,
                    fill_color=args.fill_color,
                    back_color=args.back_color,
                    version=args.version)
    print(f"Saved: {saved}")


def run_batch(args):
    infile = args.batch
    if not os.path.isfile(infile):
        print(f"Batch file not found: {infile}")
        return
    out_dir = args.output or "output_images"
    os.makedirs(out_dir, exist_ok=True)

    count = 0
    auto_index = 1
    with open(infile, "r", encoding="utf-8") as f:
        for line in f:
            name, data = parse_batch_line(line)
            if not data:
                continue
            if not name:
                name = f"qr_{auto_index}"
                auto_index += 1
            # sanitize filename a little
            safe_name = "".join(c for c in name if c.isalnum() or c in ("-", "_")).rstrip()
            if not safe_name:
                safe_name = f"qr_{auto_index}"
            out_path = os.path.join(out_dir, f"{safe_name}.png")
            try:
                make_qr(data,
                        out_path,
                        box_size=args.box_size,
                        border=args.border,
                        error=args.error,
                        fill_color=args.fill_color,
                        back_color=args.back_color,
                        version=args.version)
                print(f"[+] {out_path}")
                count += 1
            except Exception as e:
                print(f"[!] Failed to create {out_path}: {e}")
    print(f"Batch complete. {count} QR codes created in {out_dir}")


def main():
    parser = argparse.ArgumentParser(description="QR Code Generator (CLI)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_single = sub.add_parser("single", help="Generate a single QR code")
    p_single.add_argument("--data", "-d", required=True, help="Text or URL to encode")
    p_single.add_argument("--output", "-o", help="Output file path (PNG). If a directory is given, file is qr.png")
    p_single.add_argument("--box-size", type=int, default=10, help="Box size (pixel per module). Default 10")
    p_single.add_argument("--border", type=int, default=4, help="Border size (boxes). Default 4")
    p_single.add_argument("--error", choices=["L", "M", "Q", "H"], default="M",
                          help="Error correction: L (7%%), M (15%%), Q (25%%), H (30%%). Default M")
    p_single.add_argument("--fill-color", default="black", help="Fill color (default black)")
    p_single.add_argument("--back-color", default="white", help="Background color (default white)")
    p_single.add_argument("--version", type=int, default=None, help="QR version (1..40) or omit for automatic")

    p_batch = sub.add_parser("batch", help="Generate QR codes from a text file (one entry per line)")
    p_batch.add_argument("--batch", "-b", required=True, help="Path to batch text file")
    p_batch.add_argument("--output", "-o", help="Output directory for PNGs (default: output_images)")
    p_batch.add_argument("--box-size", type=int, default=10, help="Box size (pixel per module). Default 10")
    p_batch.add_argument("--border", type=int, default=4, help="Border size (boxes). Default 4")
    p_batch.add_argument("--error", choices=["L", "M", "Q", "H"], default="M",
                         help="Error correction level. Default M")
    p_batch.add_argument("--fill-color", default="black", help="Fill color (default black)")
    p_batch.add_argument("--back-color", default="white", help="Background color (default white)")
    p_batch.add_argument("--version", type=int, default=None, help="QR version (1..40) or omit for automatic")

    args = parser.parse_args()
    if args.cmd == "single":
        run_single(args)
    elif args.cmd == "batch":
        run_batch(args)


if __name__ == "__main__":
    main()
