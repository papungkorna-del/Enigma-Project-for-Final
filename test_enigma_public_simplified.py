"""Public student tests for the simplified, text-based Enigma simulator.

All rotor ring settings are fixed at A.  No third-party packages required.

Put this file next to enigma_starter_simplified.py and run:

    python -m unittest -v test_enigma_public_simplified.py

Tests intentionally import the STUDENT STARTER module, not the instructor
solution.  Tests will fail (usually with NotImplementedError) until the
corresponding TODOs in the starter file are completed.

These are development tests, not a complete assessment test suite.  Students
should also write their own tests for error handling and unusual inputs.
"""

import unittest

from enigma_starter_simplified import (
    ALPHABET,
    REFLECTOR_B,
    Plugboard,
    Reflector,
    Rotor,
    make_machine,
)


ROTOR_I = "EKMFLGDQVZNTOWYHXUSPAIBRCJ"


class TestEnigmaPublic(unittest.TestCase):
    """Small, readable tests covering the project's main learning goals."""

    def test_01_plugboard_pairs_are_reciprocal(self):
        """TODO 1: Paired letters swap both ways; other letters stay put."""
        board = Plugboard(("AB", "CD"))
        self.assertEqual(board.swap(0), 1)   # A -> B
        self.assertEqual(board.swap(1), 0)   # B -> A
        self.assertEqual(board.swap(2), 3)   # C -> D
        self.assertEqual(board.swap(3), 2)   # D -> C
        self.assertEqual(board.swap(4), 4)   # E is not connected
        self.assertEqual(board.pairs, ("AB", "CD"))

    def test_02_rotor_i_at_a_forward_and_backward(self):
        """TODOs 2, 4: Historical wiring at position A (rings fixed at A)."""
        rotor = Rotor("I", ROTOR_I, notch="Q", position="A")
        self.assertEqual(rotor.position, "A")
        self.assertEqual(ALPHABET[rotor.forward(0)], "E")   # A -> E
        self.assertEqual(ALPHABET[rotor.forward(1)], "K")   # B -> K
        self.assertEqual(ALPHABET[rotor.backward(4)], "A")  # E -> A

    def test_03_rotor_position_changes_the_mapping(self):
        """TODOs 2, 4: At position B, Rotor I maps external A to J."""
        rotor = Rotor("I", ROTOR_I, notch="Q", position="B")
        self.assertEqual(ALPHABET[rotor.forward(0)], "J")

    def test_04_rotor_forward_backward_are_inverses(self):
        """TODO 4: Check the inverse property at a few positions."""
        rotor = Rotor("I", ROTOR_I, notch="Q")
        for position in ("A", "D", "Z"):
            rotor.position = position
            for signal in range(26):
                with self.subTest(position=position, letter=ALPHABET[signal]):
                    self.assertEqual(rotor.backward(rotor.forward(signal)), signal)

    def test_05_reflector_b_is_reciprocal(self):
        """TODO 5: Reflector B connects A <-> Y, with no self-mappings."""
        reflector = Reflector(REFLECTOR_B)
        self.assertEqual(ALPHABET[reflector.reflect(0)], "Y")
        self.assertEqual(ALPHABET[reflector.reflect(24)], "A")
        for signal in range(26):
            with self.subTest(letter=ALPHABET[signal]):
                self.assertNotEqual(reflector.reflect(signal), signal)
                self.assertEqual(reflector.reflect(reflector.reflect(signal)), signal)

    def test_06_right_rotor_steps_and_wraps(self):
        """TODOs 3, 7: The right rotor moves before every encrypted letter."""
        machine = make_machine(positions="AAZ")
        machine.encipher_letter("A")
        self.assertEqual(machine.positions, "AAA")  # Right: Z -> A
        machine.encipher_letter("A")
        self.assertEqual(machine.positions, "AAB")

    def test_07_middle_rotor_double_steps(self):
        """TODO 7: Trace the historical ADU -> ADV -> AEW -> BFX sequence."""
        machine = make_machine(positions="ADU")
        for expected in ("ADV", "AEW", "BFX"):
            machine.encipher_letter("A")
            self.assertEqual(machine.positions, expected)

    def test_08_historical_encryption_example(self):
        """TODO 8: Rotors I-II-III, reflector B, AAA, no plugboard pairs."""
        self.assertEqual(make_machine().process_text("AAAAA"), "BDZGO")

    def test_09_decryption_with_fresh_identical_settings(self):
        """TODO 8: The same process decrypts when the machine is reset."""
        options = dict(positions="AAA", pairs=("AB", "CD"))
        plaintext = "HELLO WORLD"
        ciphertext = make_machine(**options).process_text(plaintext)
        recovered = make_machine(**options).process_text(ciphertext)
        self.assertEqual(recovered, "HELLOWORLD")


# ---------------------------------------------------------------------------
# Added by me: extra tests for error handling and unusual inputs.
# (Everything above this line is the original public test file, unchanged.)
# ---------------------------------------------------------------------------

class TestEnigmaStudent(unittest.TestCase):
    """My own tests: invalid input, edge cases, and bugs the public tests miss."""

    def test_10_overlapping_plugboard_pairs_rejected(self):
        """TODO 1: A letter cannot be used in two pairs."""
        with self.assertRaises(ValueError):
            Plugboard(("AB", "BC"))

    def test_11_bad_plugboard_pairs_rejected(self):
        """TODO 1: Self-pairs, wrong length, non-letters, and more than 10 pairs."""
        for bad in (("AA",), ("A",), ("A1",), ("ABC",)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    Plugboard(bad)
        eleven = ("AB", "CD", "EF", "GH", "IJ", "KL", "MN", "OP", "QR", "ST", "UV")
        with self.assertRaises(ValueError):
            Plugboard(eleven)

    def test_12_pairs_property_is_a_sorted_immutable_tuple(self):
        """TODO 1: Callers get a tuple, so they cannot change the plugboard."""
        board = Plugboard(("DC", "ba"))
        self.assertEqual(board.pairs, ("AB", "CD"))
        self.assertIsInstance(board.pairs, tuple)

    def test_13_rotor_position_validation(self):
        """TODO 2: Lowercase is accepted; bad input is rejected and changes nothing."""
        rotor = Rotor("I", ROTOR_I, notch="Q")
        rotor.position = "d"
        self.assertEqual(rotor.position, "D")
        for bad in ("?", "AB", "", 5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    rotor.position = bad
        self.assertEqual(rotor.position, "D")

    def test_14_rotor_advance_wraps_and_notch(self):
        """TODO 3: Z wraps to A; Rotor I has its notch at Q."""
        rotor = Rotor("I", ROTOR_I, notch="Q", position="Z")
        rotor.advance()
        self.assertEqual(rotor.position, "A")
        rotor.position = "Q"
        self.assertTrue(rotor.at_notch)
        rotor.advance()
        self.assertFalse(rotor.at_notch)

    def test_15_forward_backward_inverse_at_every_position(self):
        """TODO 4: backward(forward(x)) == x for all 26 windows and all 26 signals."""
        for letter in ALPHABET:
            rotor = Rotor("I", ROTOR_I, notch="Q", position=letter)
            for signal in range(26):
                self.assertEqual(rotor.backward(rotor.forward(signal)), signal)

    def test_16_invalid_reflector_rejected(self):
        """TODO 5: A reflector that maps letters to themselves is invalid."""
        with self.assertRaises(ValueError):
            Reflector(ALPHABET)

    def test_17_helloworld_reference_vector(self):
        """TODO 8: Second public reference vector from the handout (E1)."""
        self.assertEqual(make_machine().process_text("HELLOWORLD"), "ILBDAAMTAZ")

    def test_18_round_trip_with_three_plugboard_cables(self):
        """TODO 8: Two FRESH machines with the same settings undo each other."""
        settings = dict(positions="MCK", pairs=("AB", "CD", "EF"))
        ciphertext = make_machine(**settings).process_text("ATTACK")
        self.assertEqual(make_machine(**settings).process_text(ciphertext), "ATTACK")

    def test_19_no_letter_encrypts_to_itself(self):
        """TODO 5, 8: The reflector means output never equals input."""
        text = "THEQUICKBROWNFOXJUMPSOVERTHELAZYDOG" * 5
        cipher = make_machine(positions="QEV", pairs=("AB", "XY")).process_text(text)
        self.assertEqual(len(cipher), len(text))
        self.assertTrue(all(c != p for c, p in zip(cipher, text)))

    def test_20_nonletters_ignored_and_do_not_step(self):
        """TODO 8: Spaces, digits, and punctuation are dropped and never step a rotor."""
        machine = make_machine()
        self.assertEqual(machine.process_text("! 123 ?"), "")
        self.assertEqual(machine.positions, "AAA")
        self.assertEqual(make_machine().process_text("HELLO WORLD!"), "ILBDAAMTAZ")

    def test_21_final_windows_after_ten_letters(self):
        """TODO 7, 8: Matches the E3 sample session (final windows AAK)."""
        machine = make_machine()
        machine.process_text("HELLOWORLD")
        self.assertEqual(machine.positions, "AAK")

    def test_22_set_positions_is_atomic(self):
        """TODO 6: Bad input must not change ANY rotor."""
        machine = make_machine(positions="ADU")
        with self.assertRaises(ValueError):
            machine.set_positions("A?A")
        self.assertEqual(machine.positions, "ADU")
        machine.set_positions("bcd")
        self.assertEqual(machine.positions, "BCD")

    def test_23_duplicate_rotor_order_rejected(self):
        """TODO 6: The same rotor type cannot be installed twice."""
        with self.assertRaises(ValueError):
            make_machine(order=("I", "I", "II"))

    def test_24_step_rotors_directly(self):
        """TODO 7: _step_rotors alone gives the double-step trace."""
        machine = make_machine(positions="ADU")
        seen = []
        for _ in range(3):
            machine._step_rotors()
            seen.append(machine.positions)
        self.assertEqual(seen, ["ADV", "AEW", "BFX"])


if __name__ == "__main__":
    unittest.main()