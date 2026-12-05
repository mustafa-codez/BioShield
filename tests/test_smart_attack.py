from bioshield import v1, smart_attack

TEXT = ("it was the best of times it was the worst of times it was the age of wisdom it was the age of "
        "foolishness it was the epoch of belief it was the epoch of incredulity it was the season of light "
        "it was the season of darkness it was the spring of hope it was the winter of despair")


def test_smart_attack_recovers_plaintext_from_v1_mode4():
    s = v1.encrypt(TEXT, "Mkey", "4", salt=[1, 2, 3, 0])
    key, plain, L, _ = smart_attack.attack(s)
    assert plain.decode("latin-1") == TEXT          # key recovered one letter at a time
    assert L == 4
