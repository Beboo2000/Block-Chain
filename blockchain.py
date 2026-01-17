import hashlib
import time
import json

class Transaction:
    """Represents a simple transaction between two parties."""
    def __init__(self, sender, receiver, amount):
        self.sender = sender
        self.receiver = receiver
        self.amount = amount

    def to_dict(self):
        return {
            "sender": self.sender,
            "receiver": self.receiver,
            "amount": self.amount
        }

class Block:
    """Represents a single block in the blockchain."""
    def __init__(self, timestamp, transactions, previous_hash=''):
        self.timestamp = timestamp
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        """Calculates the SHA-256 hash of the block's content."""
        block_string = json.dumps({
            "timestamp": self.timestamp,
            "transactions": [tx.to_dict() for tx in self.transactions],
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True).encode()
        
        return hashlib.sha256(block_string).hexdigest()

    def mine_block(self, difficulty):
        """
        Proof of Work mechanism: 
        Repeatedly changes the nonce until the hash starts with a 
        specific number of zeros defined by difficulty.
        """
        target = "0" * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        
        print(f"Block Mined! Hash: {self.hash}")

class Blockchain:
    """The main Blockchain structure."""
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.difficulty = 4  # Number of leading zeros required
        self.pending_transactions = []
        self.mining_reward = 100

    def create_genesis_block(self):
        """Manually creates the first block (Genesis Block)."""
        return Block(time.time(), [], "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_transaction(self, transaction):
        """Adds a new transaction to the pending list."""
        self.pending_transactions.append(transaction)

    def mine_pending_transactions(self, mining_reward_address):
        """
        Groups pending transactions into a block, mines it, 
        and adds it to the chain.
        """
        new_block = Block(time.time(), self.pending_transactions, self.get_latest_block().hash)
        new_block.mine_block(self.difficulty)
        
        self.chain.append(new_block)
        
        # Reset pending transactions and reward the miner
        self.pending_transactions = [
            Transaction(None, mining_reward_address, self.mining_reward)
        ]

    def is_chain_valid(self):
        """
        Validates the integrity of the blockchain by checking 
        hashes and links.
        """
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]

            # 1. Check if the block's hash is still correct
            if current_block.hash != current_block.calculate_hash():
                print(f"Error: Block {i} has been tampered with!")
                return False

            # 2. Check if the block correctly points to the previous block
            if current_block.previous_hash != previous_block.hash:
                print(f"Error: Block {i} link to previous block is broken!")
                return False

        return True

# --- Testing the Implementation ---
if __name__ == "__main__":
    my_coin = Blockchain()

    print("--- Starting the miner ---")
    my_coin.add_transaction(Transaction("Bahaa", "sal", 50))
    my_coin.add_transaction(Transaction("sal", "joe", 25))
    my_coin.mine_pending_transactions("Miner-Address")

    print("\n--- Starting the miner again ---")
    my_coin.add_transaction(Transaction("joe", "Bahaa", 10))
    my_coin.mine_pending_transactions("Miner-Address")

    print(f"\nIs blockchain valid? {my_coin.is_chain_valid()}")

    # Demonstrating Tampering
    print("\n--- Tampering with Block 1 ---")
    my_coin.chain[1].transactions[0].amount = 1000  # Changing data
    # Note: Even if we recalculate the hash of the block, the next block's 
    # 'previous_hash' will no longer match, breaking the chain.
    
    print(f"Is blockchain valid after tampering? {my_coin.is_chain_valid()}")