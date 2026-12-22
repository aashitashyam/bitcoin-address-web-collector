"""Address validation tests.

Vectors come from BIP 173 (bech32) and BIP 350 (bech32m), plus well-known
legacy addresses. Run from the repository root with:  python -m pytest -q
"""
import pytest

from bitcoin.validator import validate_address

VALID = [
    # (address, expected type)
    ("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", "p2pkh"),   # genesis block coinbase
    ("3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy", "p2sh"),
    ("bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4", "p2wpkh"),                      # BIP 173
    ("BC1QW508D6QEJXTDG4Y5R3ZARVARY0C5XW7KV8F3T4", "p2wpkh"),                      # all upper case is allowed
    ("bc1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3qccfmv3", "p2wsh"),  # BIP 173
    ("bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqzk5jj0", "p2tr"),   # BIP 350
]

# Valid under BIP 350 but not one of the standard output types; the validator
# must accept them (the type label is implementation-defined).
VALID_FUTURE_WITNESS = [
    "bc1pw508d6qejxtdg4y5r3zarvary0c5xw7kw508d6qejxtdg4y5r3zarvary0c5xw7kt5nd6y",  # v1, 40-byte program
    "BC1SW50QGDZ25J",                                                               # v16, 2-byte program
    "bc1zw508d6qejxtdg4y5r3zarvaryvaxxpcs",                                         # v2, 16-byte program
]

INVALID = [
    "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNb",           # legacy, last character changed
    "3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLz",           # legacy, last character changed
    "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5",   # bech32, bad checksum
    "Bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4",   # mixed case is forbidden
    "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kemeawh",   # BIP 350: v0 with a bech32m checksum
    "bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqh2y7hd",  # BIP 350: v1 with a bech32 checksum
    "BC130XLXVLHEMJA6C4DQV22UAPCTQUPFHLXM9H8Z3K2E72Q4K9HCZ7VQ7ZWS8R",  # BIP 350: witness version 17
    "bc1pw5dgrnzv",                                  # BIP 350: program too short
    "bc1qr508d6qejxtdg4y5r3zarvaryv98gj9p",          # BIP 350: v0 program of invalid length
    "bc1gmk9yu",                                     # BIP 350: empty data section
    "tb1qw508d6qejxtdg4y5r3zarvary0c5xw7kxpjzsx",   # testnet address: not mainnet
    "",
    "not an address",
]


@pytest.mark.parametrize("address,expected_type", VALID)
def test_valid_addresses(address, expected_type):
    result = validate_address(address)
    assert result is not None, f"{address} should be valid"
    assert result["type"] == expected_type
    assert result["network"] == "mainnet"


@pytest.mark.parametrize("address", VALID_FUTURE_WITNESS)
def test_valid_future_witness_versions(address):
    assert validate_address(address) is not None


@pytest.mark.parametrize("address", INVALID)
def test_invalid_addresses(address):
    assert validate_address(address) is None
