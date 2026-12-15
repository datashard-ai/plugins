#!/usr/bin/env python3
"""Build an explicit, hook-free OpenAI distribution ZIP (no deployment)."""
import argparse
import json
import re
import struct
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent / "datashard"
SKILLS = ("skills/search-datashard/SKILL.md", "skills/save-to-datashard/SKILL.md")


def https_url(value):
    try:
        url = urlsplit(value)
        host = url.hostname
        port = url.port
    except ValueError:
        raise argparse.ArgumentTypeError("invalid HTTPS URL") from None
    if (url.scheme != "https" or not host or url.username is not None or
            url.password is not None or url.fragment or url.query or
            not re.fullmatch(r"[a-zA-Z0-9.-]+", host) or "." not in host or
            host.endswith((".invalid", ".example", ".localhost", ".test")) or
            host in {"example.com", "example.net", "example.org"} or
            any(c.isspace() or c in "{}\\" for c in value) or port not in (None, 443)):
        raise argparse.ArgumentTypeError("use a public HTTPS URL without credentials, query or fragment")
    return value


def template_pattern(value):
    names = re.findall(r"\{([A-Za-z][A-Za-z0-9_]*)\}", value)
    if not names or len(names) != len(set(names)):
        raise ValueError("template needs unique named placeholders")
    sample = re.sub(r"\{[A-Za-z][A-Za-z0-9_]*\}", "placeholder", value)
    https_url(sample)
    if "{" in sample or "}" in sample:
        raise ValueError("invalid template placeholder")
    # Only allow a whole subdomain label or a whole path segment per placeholder.
    if any(not re.search(r"(?:[./])\{" + re.escape(n) + r"\}(?=[./]|$)", value)
           for n in names):
        raise ValueError("placeholder must be a whole label or path segment")
    # Keep a fixed public hostname suffix; never accept an arbitrary host.
    host = urlsplit(sample).hostname
    if len(host.split(".")) < 3 and "{" in urlsplit(value).netloc:
        raise ValueError("template needs a fixed domain suffix")
    parts = re.split(r"(\{[A-Za-z][A-Za-z0-9_]*\})", value)
    return re.compile("".join(r"[A-Za-z0-9_-]+" if p.startswith("{") else re.escape(p)
                              for p in parts) + r"\Z")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", required=True, choices=("template", "fixed"))
    p.add_argument("--template", action="append", default=[])
    for option in ("mcp-url", "website", "support", "privacy", "terms"):
        p.add_argument("--" + option, required=True, type=https_url)
    for option in ("authorization-url", "token-url", "registration-url"):
        p.add_argument("--" + option, type=https_url)
    p.add_argument("--logo", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args(argv)
    if not urlsplit(args.mcp_url).path.endswith("/mcp"):
        p.error("MCP URL must end in /mcp")
    endpoints = (args.authorization_url, args.token_url, args.registration_url)
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    mcp = json.loads((ROOT / "mcp.json").read_text(encoding="utf-8"))
    server = mcp["mcpServers"]["datashard"]
    server["url"] = args.mcp_url
    extension = server["extensions"]["com.openai"]
    auth = extension["auth"]
    if args.mode == "template":
        if any(endpoints) or not args.template or len(set(args.template)) != len(args.template):
            p.error("template mode requires distinct URL patterns and discovers OAuth endpoints")
        try:
            patterns = [template_pattern(t) for t in args.template]
            for t in args.template:
                if not t.endswith("/mcp"):
                    raise ValueError("template must end in /mcp")
        except (ValueError, argparse.ArgumentTypeError) as exc:
            p.error(str(exc))
        if not any(pattern.fullmatch(args.mcp_url) for pattern in patterns):
            p.error("example MCP URL must match a template")
        extension["urlTemplates"] = args.template
    else:
        if args.template or not all(endpoints):
            p.error("fixed mode needs all three DCR OAuth endpoints and no template")
        extension.pop("urlTemplates", None)
        auth.update(authorizationUrl=endpoints[0], tokenUrl=endpoints[1], registrationUrl=endpoints[2])
    interface = manifest["extensions"]["com.openai"]["interface"]
    interface.update(websiteURL=args.website, supportURL=args.support,
                     privacyPolicyURL=args.privacy, termsOfServiceURL=args.terms,
                     logo="./assets/logo.png", composerIcon="./assets/logo.png")
    manifest["homepage"] = args.website
    # PNG signature and IHDR dimensions; full image decoding is left to the submission validator.
    logo = args.logo.read_bytes()
    if (len(logo) < 33 or len(logo) > 5 * 1024 * 1024 or
            logo[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"):
        p.error("logo must be a PNG under 5 MiB")
    width, height = struct.unpack(">II", logo[16:24])
    if width != height or not 48 <= width <= 4096:
        p.error("logo must be square, 48–4096 pixels")
    # Read only explicit public package files, never recursively archive the repository.
    skills = {}
    for name in SKILLS:
        path = ROOT / name
        if any(part.is_symlink() for part in (path, *path.parents) if part != ROOT.parent.parent):
            p.error("symlinks are not allowed in package paths")
        skills[name] = path.read_bytes()
    with zipfile.ZipFile(args.output, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in (("plugin.json", manifest), ("mcp.json", mcp)):
            archive.writestr(name, json.dumps(data, indent=2) + "\n")
        for name, data in skills.items():
            archive.writestr(name, data)
        archive.writestr("assets/logo.png", logo)
    print(args.output)


if __name__ == "__main__":
    main()
