# Lantern Rule Revision Gate — offline verification demo

A synthetic grant screen that demonstrates an important distinction: a
receipt can still verify for a superseded funding rule, but a current
reviewer should reject it. No actual grant, applicant, client, or business
information is present. No external API or model calls are required to run it.

The fictional applicant has 17 employees and requests $12,000. Revision 1
accepts up to 25 and $15,000; revision 2 lowers both limits to 12 and $10,000
and moves the deadline earlier. Both receipts independently replay against
their own pinned V5 images. The supplied trusted-current-demo.json is an
explicit fictional reviewer choice, not automatically inferred from dates.
A replay of revision 1 does not authorize current use. Revision 2 fails
both thresholds. A separate test confirms that the exact same application
would pass the old preliminary rules.

## Reviewer reproducibility
Node 24 and Python 3.11+; npm package lock pins the public CLI, Box and MCP
versions. Install only the existing package-lock dependencies:
```
npm ci --ignore-scripts --no-audit --no-fund
python prepare_receiver.py
python gate.py
python -m unittest -v test_gate
```
Use a writable npm cache if necessary. No registry credentials or paid
service are required. Both mounted images use a dedicated synthetic
HOME and an explicit read-only policy. Receipt export is redacted; query
strings are public fictional data. No memory/transcripts scopes built.

The original rule fixtures are in source/v1 and source/v2. The two
proof folders preserve actual original exported images, redacted portable
receipt JSON, search/get output, CLI verify and cite JSON.
Run the official verifier and citation command independently:
```
node_modules/.bin/knolo receipt verify proof/v1/receipt.json --pack proof/v1/skills.v5
node_modules/.bin/knolo receipt cite proof/v1/receipt.json --pack proof/v1/skills.v5
node_modules/.bin/knolo receipt verify proof/v2/receipt.json --pack proof/v2/skills.v5
node_modules/.bin/knolo receipt cite proof/v2/receipt.json --pack proof/v2/skills.v5
```
The gate reruns verification instead of trusting stored results, checks
the trusted pin, and retrieves the receipt-authorized rule object from
the locally pinned image. It never starts or submits a grant. Real terms,
applicant evidence, rule authority, current pin and consent must be
independently verified for any real use. The prototype demonstrates one
fictional policy revision, not a guarantee of real funding eligibility.

Published original Knolo guides used for tool commands:
https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md
https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/receipt-bundle.md

## License and AI disclosure
Original demo code and fictional rule content produced and tested by an
OpenAI AI assistant. Apache-2.0; see LICENSE. Dependencies retain their
respective licenses. The human entrant is responsible for the submission.
No credentials, private memory, transcripts, user or client data are included.
