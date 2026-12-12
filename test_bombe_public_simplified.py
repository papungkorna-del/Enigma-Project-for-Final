"""Public tests for the Phase 2 Bombe-inspired student starter.

Put this file beside:
    enigma_starter_simplified.py  (your COMPLETED Phase 1 implementation)
    bombe_starter_simplified.py   (your Phase 2 work)

Run: python -m unittest -v test_bombe_public_simplified.py

Failures from NotImplementedError are expected while TODOs remain.
"""
import unittest
from bombe_starter_simplified import (
    normalize, crib_alignments, CribMenu, BombeSimulator,
    CandidateChecker, _core_tables,
)
from enigma_starter_simplified import make_machine

# Independent public-test fixture. These are NOT the two graded intercepts.
PUBLIC_PLAINTEXT = 'CRYPTOGRAPHYANDCODING'
PUBLIC_CIPHERTEXT = 'ICXMSKDITVZQCTWTMBOYI'
PUBLIC_CRIB = PUBLIC_PLAINTEXT
ORDER = ('I', 'II', 'III')


class TestBombePublic(unittest.TestCase):
    def test_01_normalization_and_invalid_alignments(self):
        self.assertEqual(normalize('Hello, world!'), 'HELLOWORLD')
        self.assertEqual(crib_alignments('QAXD', 'AB'), [0, 2])
        self.assertEqual(crib_alignments('AXYZ', 'A'), [1, 2, 3])

    def test_02_menu_edges_and_degree(self):
        menu = CribMenu('QAZB', 'HI', 1)
        self.assertEqual(menu.edges, ((1,'H','A'),(2,'I','Z')))
        self.assertEqual(menu.degrees(), {'A':1,'H':1,'I':1,'Z':1})
        self.assertEqual(menu.suggested_test_letter(), 'A')

    def test_03_rotor_core_matches_phase1(self):
        tables = _core_tables(ORDER, 'AAA', 2)
        self.assertEqual(len(tables), 3)
        for t in tables:
            self.assertEqual(len(t), 26)
            for x in range(26):
                self.assertEqual(t[t[x]], x)  # Enigma core is an involution
        machine = make_machine()
        for i in range(3):
            self.assertEqual(chr(tables[i][0] + 65), machine.encipher_letter('A'))

    def test_04_exhaustive_search_with_given_candidate_windows(self):
        ciphertext = make_machine(positions='ABC').process_text('HELLOWORLD')
        attack = BombeSimulator(ciphertext, 'HELLOWORLD')
        matches = attack.search_no_plugboard(
            orders=[ORDER], offsets=[0], positions=['AAA','ABC','ZZZ'])
        self.assertEqual(matches, [(ORDER, 'ABC', 0)])

    def test_05_reciprocal_plugboard_constraint_propagation(self):
        attack = BombeSimulator(PUBLIC_CIPHERTEXT, PUBLIC_CRIB)
        info = attack.propagate(attack.menu(0), ORDER, 'ABC', 'C', 'M')
        self.assertEqual(info['pairs'], ('AZ','BY','CM'))
        self.assertEqual(info['mapping']['A'], 'Z')
        self.assertEqual(info['mapping']['Z'], 'A')
        self.assertEqual(info['checked_edges'], len(PUBLIC_CRIB))
        self.assertEqual(info['unresolved_edges'], 0)

    def test_06_bad_plugboard_hypothesis_is_rejected(self):
        attack = BombeSimulator(PUBLIC_CIPHERTEXT, PUBLIC_CRIB)
        with self.assertRaises(ValueError):
            attack.propagate(attack.menu(0), ORDER, 'ABC', 'C', 'A')

    def test_07_guided_bombe_stops(self):
        attack = BombeSimulator(PUBLIC_CIPHERTEXT, PUBLIC_CRIB)
        stops = attack.run_menu(attack.menu(0), ORDER, ['AAA','ABC','ZZZ'])
        self.assertTrue(any(s['positions']=='ABC' and s['guessed_partner']=='M'
                            and s['pairs']==('AZ','BY','CM') for s in stops))

    def test_08_checker_recovers_plaintext_with_full_key(self):
        checker = CandidateChecker(PUBLIC_CIPHERTEXT, PUBLIC_CRIB, 0)
        ok = checker.check(ORDER, 'ABC', ('AZ','BY','CM'))
        self.assertTrue(ok['matches_crib'])
        self.assertEqual(ok['plaintext'], PUBLIC_PLAINTEXT)
        wrong = checker.check(ORDER, 'AAA', ())
        self.assertFalse(wrong['matches_crib'])


# ---------------------------------------------------------------------------
# Added by me: extra tests (invalid crib, contradiction, false positive, ...).
# Everything above this line is the original public test file, unchanged.
# ---------------------------------------------------------------------------
CASE_A = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
CASE_B = 'PBFOFEPATRCLANWUMDYLLECSCMBTU'
WETTER = 'WETTERVORHERSAGE'
WETTER_PLAIN = 'WETTERVORHERSAGEFOLGTAMMORGEN'


class TestBombeStudent(unittest.TestCase):
    """My own tests for invalid input, contradictions and false positives."""

    # ---- invalid crib -----------------------------------------------------
    def test_09_invalid_crib_is_rejected(self):
        with self.assertRaises(ValueError):
            BombeSimulator(CASE_A, '123 !?')          # no letters left after normalize
        with self.assertRaises(ValueError):
            crib_alignments(CASE_A, '')
        with self.assertRaises(ValueError):
            CribMenu('QAXD', 'AB', 1)                # offset 1 has a collision (A == A)
        with self.assertRaises(ValueError):
            CribMenu('QAXD', 'AB', 5)                # offset out of bounds

    def test_10_crib_longer_than_ciphertext_has_no_alignment(self):
        self.assertEqual(crib_alignments('AB', 'ABC'), [])
        self.assertEqual(BombeSimulator('AB', 'ABC').search_no_plugboard(), [])

    # ---- contradictions ---------------------------------------------------
    def test_11_contradiction_and_too_many_pairs_raise(self):
        attack = BombeSimulator(CASE_B, WETTER)
        menu = attack.menu(0)
        with self.assertRaises(ValueError):           # wrong guess: contradiction
            attack.propagate(menu, ORDER, 'AAA', 'E', 'A')
        with self.assertRaises(ValueError):           # right guess needs 3 pairs
            attack.propagate(menu, ORDER, 'PRA', 'E', 'N', max_pairs=2)

    def test_12_run_menu_discards_contradictions(self):
        attack = BombeSimulator(CASE_B, WETTER)
        menu = attack.menu(0)
        self.assertEqual(menu.suggested_test_letter(), 'E')
        self.assertEqual(attack.run_menu(menu, ORDER, ['AAA']), [])
        self.assertEqual(attack.run_menu(menu, ORDER, ['ZZZ']), [])
        stops = attack.run_menu(menu, ORDER, ['AAA', 'PRA', 'ZZZ'])
        self.assertEqual(len(stops), 1)
        self.assertEqual(stops[0]['positions'], 'PRA')
        self.assertEqual(stops[0]['guessed_partner'], 'N')
        self.assertEqual(stops[0]['pairs'], ('AT', 'EN', 'RS'))
        self.assertEqual(stops[0]['unresolved_edges'], 3)   # a PARTIAL stop

    # ---- false positives / nonunique candidates ---------------------------
    def test_13_short_crib_gives_nonunique_candidates(self):
        attack = BombeSimulator(CASE_A, 'WE')
        matches = attack.search_no_plugboard(orders=[ORDER], offsets=[0])
        windows = [w for _, w, _ in matches]
        self.assertGreater(len(windows), 1)           # many keys fit a 2-letter crib
        self.assertIn('MCK', windows)                 # ...and the true key is one of them

    def test_14_false_positive_fails_when_checking_more_ciphertext(self):
        attack = BombeSimulator(CASE_A, 'WE')
        wrong = next(w for _, w, _ in attack.search_no_plugboard(orders=[ORDER], offsets=[0])
                     if w != 'MCK')
        checker = CandidateChecker(CASE_A, 'WE', 0)
        self.assertTrue(checker.check(ORDER, wrong)['matches_crib'])   # fits the crib...
        self.assertNotEqual(checker.check(ORDER, wrong)['plaintext'], WETTER_PLAIN)
        self.assertEqual(checker.check(ORDER, 'MCK')['plaintext'], WETTER_PLAIN)

    # ---- the two classroom cases -----------------------------------------
    def test_15_case_a_all_alignments_find_only_mck(self):
        attack = BombeSimulator(CASE_A, WETTER)
        self.assertEqual(attack.alignments(), [0, 2, 3, 4, 7, 8, 11, 13])
        self.assertEqual(attack.search_no_plugboard(orders=[ORDER]), [(ORDER, 'MCK', 0)])
        self.assertEqual(make_machine(positions='MCK').process_text(CASE_A), WETTER_PLAIN)

    def test_16_case_b_partial_pairs_vs_full_check(self):
        checker = CandidateChecker(CASE_B, WETTER, 0)
        full = checker.check(ORDER, 'PRA', ('AT', 'EN', 'RS'))
        self.assertTrue(full['matches_crib'])
        self.assertEqual(full['plaintext'], WETTER_PLAIN)
        self.assertFalse(checker.check(ORDER, 'PRA', ('EN',))['matches_crib'])

    def test_17_core_tables_reject_bad_input(self):
        with self.assertRaises(ValueError):
            _core_tables(('I', 'I', 'II'), 'AAA', 2)  # duplicate rotor
        with self.assertRaises(ValueError):
            _core_tables(ORDER, 'AA', 2)              # not three windows


if __name__=='__main__':
    unittest.main()
