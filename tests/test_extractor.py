"""Candidate extraction and source classification tests (no network)."""
from bitcoin.extractor import extract_context, find_candidates
from bitcoin.validator import validate_address
from crawler.classify import classify_source

GENESIS = "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"
SEGWIT = "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4"


def test_finds_legacy_and_segwit_addresses_in_text():
    text = f"Donate to {GENESIS} or to {SEGWIT}. Thank you!"
    assert find_candidates(text) == [GENESIS, SEGWIT]


def test_candidates_are_deduplicated_in_order():
    text = f"{SEGWIT} then {GENESIS} then {SEGWIT} again"
    assert find_candidates(text) == [SEGWIT, GENESIS]


def test_address_inside_a_longer_token_is_not_a_candidate():
    assert find_candidates(f"x{GENESIS}y") == []


def test_regex_match_is_not_enough_checksum_decides():
    corrupted = GENESIS[:-1] + "b"
    assert find_candidates(f"send to {corrupted}") == [corrupted]
    assert validate_address(corrupted) is None


def test_context_window_surrounds_the_address():
    text = "a" * 500 + f" pay {GENESIS} now " + "b" * 500
    context = extract_context(text, GENESIS, window=50)
    assert GENESIS in context
    assert len(context) == len(GENESIS) + 100


def test_context_is_empty_when_address_is_absent():
    assert extract_context("nothing here", GENESIS) == ""


def test_classify_source():
    assert classify_source("https://example.org/donate", "Support us") == "donation"
    assert classify_source("https://example.org/forum/thread/12", "Hello") == "forum"
    assert classify_source("https://example.org/", "Home") == "unknown"
