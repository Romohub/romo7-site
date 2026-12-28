# OrbitSplit

One tip for a clip, split three ways in **one Stellar transaction**:
creator 70%, editor 20%, platform 10%, with the clip ID in the memo.
The transaction itself is the receipt — anyone can verify who got what.

## Who it is for
Short-form clipping studios and creator teams where one piece of content
has several earners (creator, editor, platform) and payouts are still
tracked in spreadsheets.

## How to run
```bash
python3 -m venv .venv && .venv/bin/pip install stellar-sdk
.venv/bin/python proof_testnet.py   # testnet proof, writes proof.json
open index.html                     # split calculator / demo page
```
The proof script generates throwaway **testnet** accounts, funds them via
Friendbot, and submits a single multi-operation payment transaction.
Secrets are kept in memory only and never written to disk.
`proof.json` records the public keys, split, memo and transaction hash.

## Status (honest)
- Demo page and split logic: done.
- Testnet transaction builder: builds and signs locally (verified dry-run).
- Live testnet submission: DONE. Tx c1f7d4d623c4f3edeb022e0d94a42e68e680ed1fc2f57d50db6ab3b94993afae (ledger 6490349), proof.json in repo.
- Mainnet / wallet connect (Freighter): not built yet.

## Why Stellar
Multi-operation transactions make the split atomic: all three payouts land
together or none do, for one tiny fee, with a memo that ties money to content.
