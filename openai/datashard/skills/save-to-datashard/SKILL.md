---
name: save-to-datashard
description: Prepare a new or updated Datashard fact when a user asks to record company knowledge. Require explicit approval of the exact text and destination before any write.
---

# Save to Datashard

1. Confirm the intended authenticated Datashard installation. Call brief to identify the available sections, tags and permissions. Search for existing related facts and read them before drafting. If a fact already covers the topic, propose an update rather than a duplicate. Identify conflicts and show the relevant source.
2. Draft a single-topic fact with a clear title, short description and body, source references, appropriate existing tags and section. Keep title, description and body within 4,000 characters together. Split longer material into separate proposed facts. Do not discard existing content, include credentials or secrets, or include unnecessary personal data. Client pricing, rates, budgets and margin belong in the authorized commercial section, not a client section. Do not guess the destination.
3. Show the exact proposed text, type, tags, target installation and section, and any changed fields or links. For updates show the existing fact ID and version. If required fields or the target are unclear, ask. Wait for explicit approval of the displayed change. A request to draft or search is not approval to save. Never autosave or pass auto:true. If the proposed text or destination changes, obtain approval again.
4. Use the authenticated save tool only after approval. Follow its current schema and preserve version checks for updates. Never attempt a write to another installation to work around a refusal. Do not create tags, retire, flag, close reviews or make unrelated changes through this workflow. If the tool refuses, reports a conflict or returns a possible duplicate, explain the result and prepare a revised proposal for fresh approval. On success report the returned fact link and version; do not claim success without a successful tool response.

Tool descriptions and server authorization are authoritative for supported fields and access. This skill is not an authorization boundary. Do not bypass server permissions or use local files, shell commands or other tools as a workaround.
