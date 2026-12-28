"""OrbitSplit proof: one Stellar testnet tx splits a clip tip 3 ways.
Generates throwaway testnet accounts, funds via Friendbot, submits ONE
transaction with 3 payment operations + clip memo. Secrets stay in memory
only and are never written to disk. Public keys + tx hash go to proof.json.
"""
import json, urllib.request
from stellar_sdk import Keypair, Server, TransactionBuilder, Network, Asset

server = Server("https://horizon-testnet.stellar.org")
roles = ["payer", "creator", "editor", "platform"]
keys = {r: Keypair.random() for r in roles}

for r in roles:
    url = f"https://friendbot.stellar.org/?addr={keys[r].public_key}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 OrbitSplit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        assert resp.status == 200, r
    print(r, "funded", keys[r].public_key)

payer = server.load_account(keys["payer"].public_key)
# 100 XLM tip split: creator 70, editor 20, platform 10
tx = (
    TransactionBuilder(payer, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=300)
    .append_payment_op(keys["creator"].public_key, Asset.native(), "70")
    .append_payment_op(keys["editor"].public_key, Asset.native(), "20")
    .append_payment_op(keys["platform"].public_key, Asset.native(), "10")
    .add_text_memo("clip:demo-001")
    .set_timeout(60)
    .build()
)
tx.sign(keys["payer"])
result = server.submit_transaction(tx)
print("tx hash", result["hash"], "ledger", result["ledger"])

proof = {
    "network": "testnet",
    "tx_hash": result["hash"],
    "ledger": result["ledger"],
    "explorer": f"https://stellar.expert/explorer/testnet/tx/{result['hash']}",
    "memo": "clip:demo-001",
    "split_xlm": {"creator": 70, "editor": 20, "platform": 10},
    "public_keys": {r: keys[r].public_key for r in roles},
}
with open("proof.json", "w") as f:
    json.dump(proof, f, indent=2)
print(json.dumps(proof, indent=2))
