import hashlib
import time
from ecdsa import SigningKey, SECP256k1

users = ["A", "B", "C", "X", "Y", "Z"]

private_keys = {}
public_keys = {}

for user in users:
    sk = SigningKey.generate(curve=SECP256k1)
    vk = sk.get_verifying_key()
    private_keys[user] = sk
    public_keys[user] = vk

def create_transaction(sender, recipient, amount):
    return{
        "amount": amount,
        "sender": sender,
        "recipient": recipient,
    }

def hash_transaction(transaction):
    tx_string = f"{transaction['sender']}|{transaction['recipient']}|{transaction['amount']}"
    return hashlib.sha256(tx_string.encode()).hexdigest()

def sign_transaction(transaction, sender_private_key):
    tx_hash = hash_transaction(transaction)
    signature = sender_private_key.sign(tx_hash.encode())
    return signature

def verify_transaction(transaction, sender_public_key):
    tx_hash = hash_transaction(transaction)
    signature = transaction['signature']
    try:
        return sender_public_key.verify(signature, tx_hash.encode())
    except:
        return False

genesis_block = {
    "index" : 0,
    "timestamp" : str(time.time()),
    "transaction": "Genesis Block",
    "previous_hash" : "0",
    "hash" : "0"
}

block_string = f"{genesis_block}"
genesis_block['hash'] = hashlib.sha256(block_string.encode()).hexdigest()

print("Genesis blokk létrehozva:")

block_chain = [genesis_block]

def merkel_root(tx_hashes):
    current_level = tx_hashes
    while len(current_level) > 1:
        next_level = []
        for i in range(0, len(current_level), 2):
            left_hash = current_level[i]
            right_hash = current_level[i + 1]
            combined_hash = hashlib.sha256((left_hash + right_hash).encode()).hexdigest()
            next_level.append(combined_hash)
        current_level = next_level
    return current_level[0]

def is_power_of_two(n):
    return n > 0 and (n & (n - 1)) == 0

def make_block(transactions, difficulty=4):

    if not is_power_of_two(len(transactions)):
        print(f"Figyelmeztetés: {len(transactions)} tranzakció nem 2 hatványa, de a blokkot így is létrehozzuk.")

    previous_block = block_chain[-1]
    index = previous_block['index'] + 1
    timestamp = str(time.time())
    previous_hash = previous_block['hash']

    nonce = 0
    while True:
        tx_hash = [hash_transaction(tx) for tx in transactions]
        root = merkel_root(tx_hash)
        block_string = f"{index}{timestamp}{root}{previous_hash}{nonce}"
        block_hash = hashlib.sha256(block_string.encode()).hexdigest()
        if block_hash.startswith("0" * difficulty):
            break
        nonce += 1

    new_block = {
        "index": index,
        "timestamp": timestamp,
        "root": root,
        "transactions": transactions,
        "transactions_hash": tx_hash,
        "previous_hash": previous_hash,
        "nonce": nonce,
        "hash": block_hash
    }

    return new_block

tx1 = create_transaction("A", "X", 1)
tx2 = create_transaction("B", "Y", 2)
tx3 = create_transaction("C", "Z", 10)
tx4 = create_transaction("Z", "B", 2)

tx1['signature'] = sign_transaction(tx1, private_keys["A"])
tx2['signature'] = sign_transaction(tx2, private_keys["B"])
tx3['signature'] = sign_transaction(tx3, private_keys["C"])
tx4['signature'] = sign_transaction(tx4, private_keys["Z"])

valid_transactions = []
for tx in [tx1,tx2,tx3,tx4]:
    if verify_transaction(tx, public_keys[tx['sender']]):
        valid_transactions.append(tx)

block_chain.append(make_block(valid_transactions))

for block in block_chain:
    print(block)