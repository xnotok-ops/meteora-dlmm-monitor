"""
Meteora DLMM LP Management Bot
Bot untuk monitoring dan managing liquidity positions di Meteora
"""

import os
import time
import json
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solana.rpc.api import Client
from solana.rpc.commitment import Confirmed
from dotenv import load_dotenv
import base58

load_dotenv()


class MeteoraLPBot:
    def __init__(self):
        """Initialize bot dengan Solana connection"""
        self.rpc_url = os.getenv("RPC_URL", "https://api.mainnet-beta.solana.com")
        self.client = Client(self.rpc_url)

        private_key = os.getenv("PRIVATE_KEY")
        if not private_key:
            raise Exception("PRIVATE_KEY not found in .env file!")

        self.wallet = self.load_wallet(private_key)
        print("Wallet loaded: " + str(self.wallet.pubkey()))

        # Meteora DLMM Program ID
        self.meteora_program = Pubkey.from_string(
            "LBUZKhRxPF3XUpBCjp4YzTKgLccjZhTSDM9YuVaPwxo"
        )

        # Bot configuration
        self.check_interval = int(os.getenv("CHECK_INTERVAL", 300))
        self.auto_compound = True

    def load_wallet(self, private_key_str):
        """Load wallet dari private key string"""
        try:
            private_key_bytes = base58.b58decode(private_key_str)
            return Keypair.from_bytes(private_key_bytes)
        except Exception:
            key_array = json.loads(private_key_str)
            return Keypair.from_bytes(bytes(key_array))

    def get_balance(self):
        """Get SOL balance dari wallet"""
        try:
            balance = self.client.get_balance(self.wallet.pubkey())
            sol_balance = balance.value / 1e9
            return sol_balance
        except Exception as e:
            print("Error getting balance: " + str(e))
            return 0

    def get_lp_positions(self):
        """Fetch LP positions dari wallet"""
        positions = []
        try:
            from solana.rpc.types import TokenAccountOpts

            opts = TokenAccountOpts(program_id=Pubkey.from_string(
                "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
            ))

            response = self.client.get_token_accounts_by_owner(
                self.wallet.pubkey(), opts
            )

            accounts = []
            if hasattr(response, 'value'):
                accounts = response.value
            elif isinstance(response, dict) and 'result' in response:
                accounts = response['result'].get('value', [])

            for account in accounts:
                try:
                    pubkey_str = str(account.pubkey) if hasattr(account, 'pubkey') else str(account.get('pubkey', ''))

                    parsed = None
                    if hasattr(account, 'account'):
                        data = account.account.data
                        if hasattr(data, 'parsed'):
                            parsed = data.parsed
                    elif isinstance(account, dict):
                        parsed = account.get('account', {}).get('data', {}).get('parsed', None)

                    mint = 'unknown'
                    balance = 0
                    decimals = 0

                    if parsed:
                        if isinstance(parsed, dict):
                            info = parsed.get('info', {})
                            mint = info.get('mint', 'unknown')
                            token_amount = info.get('tokenAmount', {})
                            balance = token_amount.get('uiAmount', 0)
                            decimals = token_amount.get('decimals', 0)
                        elif hasattr(parsed, 'info'):
                            info = parsed.info
                            mint = getattr(info, 'mint', 'unknown')
                            ta = getattr(info, 'tokenAmount', None)
                            if ta:
                                balance = getattr(ta, 'uiAmount', 0)
                                decimals = getattr(ta, 'decimals', 0)

                    positions.append({
                        "pubkey": pubkey_str,
                        "mint": mint,
                        "balance": balance,
                        "decimals": decimals
                    })

                except Exception:
                    continue

            print("Found " + str(len(positions)) + " token accounts")

            if positions:
                print("\nToken Accounts:")
                for i, pos in enumerate(positions[:10], 1):
                    mint_short = pos['mint'][:8] + "..." if len(str(pos['mint'])) > 8 else pos['mint']
                    print("  " + str(i) + ". Mint: " + mint_short + " | Balance: " + str(pos['balance']))

        except Exception as e:
            print("Error fetching positions: " + str(e))

        return positions

    def monitor_positions(self):
        """Monitor LP positions secara real-time"""
        print("\nStarting position monitoring...")
        print("Check interval: " + str(self.check_interval) + " seconds")
        print("Press Ctrl+C to stop\n")

        try:
            while True:
                print("\n" + time.strftime('%Y-%m-%d %H:%M:%S'))

                balance = self.get_balance()
                print("Wallet Balance: " + str(round(balance, 4)) + " SOL")

                self.get_lp_positions()

                print("\nWaiting " + str(self.check_interval) + " seconds...")
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            print("\n\nBot stopped by user")

    def run(self):
        """Main function untuk run bot"""
        print("=" * 60)
        print("METEORA DLMM LP MANAGEMENT BOT")
        print("=" * 60)
        print("Wallet: " + str(self.wallet.pubkey()))
        print("RPC: " + self.rpc_url)
        print("=" * 60)

        self.monitor_positions()


if __name__ == "__main__":
    try:
        bot = MeteoraLPBot()
        bot.run()
    except Exception as e:
        print("\nError: " + str(e))
        print("Pastikan file .env sudah dibuat dengan PRIVATE_KEY yang valid!")
