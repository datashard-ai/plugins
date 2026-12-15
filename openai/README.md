# Datashard for ChatGPT and the OpenAI Plugins Directory

This is a separate portable Agent Plugins distribution target. The existing Claude Code, Codex CLI and Cursor packages and marketplace pins are unchanged. No server code, local hooks, customer configuration or credentials are distributed here.

## Connect directly today

In ChatGPT, open Plugins, select +, then Add custom MCP server (availability depends on account/workspace settings). Enter the HTTPS MCP URL supplied by your Datashard administrator, select OAuth, review the warning and create the connection as a plugin. Sign in to that installation. Verify the connection with a read-only company knowledge question. This is a custom connection, not a public directory listing.

## Public distribution

The checked-in MCP manifest is a **template candidate**, not a production endpoint: the example.invalid URL and pattern are deliberately non-resolvable and must be replaced at build time using the confirmed public deployment convention. Dynamic client registration (DCR) must be supported by the real endpoint. OpenAI limits templates to developers it already trusts; obtain eligibility before submitting a template.

Alternatively use a single real public MCP endpoint with server-side tenant authorization, or a fixed endpoint for an authorized installation. Do not route requests by an untrusted model-supplied tenant identifier. Do not publish private installation URLs. A fixed submission requires explicit OAuth authorization, token and registration URLs for DCR. The build script supports either mode without changing the server.

Build from a reviewed, versioned commit (not unreviewed working-tree changes), with verified public product/legal URLs and the approved square PNG brand icon. Example (replace every uppercase argument; no credentials):

```sh
python3 openai/build.py --mode template \
  --template 'https://{tenant}.YOUR-PUBLIC-DOMAIN/mcp' \
  --mcp-url https://demo.YOUR-PUBLIC-DOMAIN/mcp \
  --website https://YOUR-PUBLIC-DOMAIN \
  --support https://YOUR-PUBLIC-DOMAIN/support \
  --privacy https://YOUR-PUBLIC-DOMAIN/privacy \
  --terms https://YOUR-PUBLIC-DOMAIN/terms \
  --logo /path/to/approved-logo.png --output /tmp/datashard-openai.zip
```

For fixed mode replace `--mode template --template ...` with `--mode fixed`, use the verified real MCP URL, and add `--authorization-url`, `--token-url` and `--registration-url`. The script supports DCR only; if the endpoint does not support it, update the packaging after verifying the supported OAuth client mode. It does not contact the endpoint, validate live OAuth metadata, or certify OpenAI acceptance.

Review the ZIP contents and upload through the OpenAI plugin submission portal. Confirm developer and domain verification, applicable review account/test cases and demo requirements. Test authentication, read/write permissions, exact-text approval, duplicate/conflict behavior, revoked access and cross-tenant denial using a dedicated test installation before submission. Do not submit secrets in a ZIP. The public skill deliberately requires explicit approval for every save; unlike local client packages, this package has no project-file hook or automatic save path. Server authorization must enforce all access and tenant boundaries independently.

Maintainers: increment the portable manifest version for each distribution update, and use the same human review and seven-day soak policy as the existing packages before public upload. OpenAI uploads are separate from the marketplace pin mechanism and are never automatic. The build only includes an explicit list of package files. Run `python3 -m unittest discover -s tests -p 'test_*.py'` before building.

References: [package specification](https://developers.openai.com/plugins/build/plugins), [authentication](https://developers.openai.com/plugins/build/auth), [submission](https://developers.openai.com/plugins/deploy/submission).
