# Text-Based Enigma Simulator (Phase 1)

A simplified three-rotor Enigma I simulator in Python, built with four
cooperating classes: `Plugboard`, `Rotor`, `Reflector`, and `EnigmaMachine`.

## Requirements
- Python 3.10 or newer
- No third-party packages

## Files
- `enigma_starter_simplified.py` - the simulator (classes, `make_machine()` factory, and a command-line `main()`)
- `test_enigma_student.py` - unit tests (the 9 original public tests plus 15 of my own, 24 in total)
- `README.md` - this file

## How to run

Interactive program:

    python enigma_starter_simplified.py

Example session:

    Starting windows [AAA]: AAA
    Plugboard pairs (e.g. AB CD):
    Message: HELLOWORLD
    Output: ILBDAAMTAZ
    Final windows: AAK

To decrypt, run the program again with the SAME starting windows and the SAME
plugboard pairs, and type the ciphertext as the message.

Run the tests and doctests:

    python -m unittest -v test_enigma_student.py
    python -m doctest -v enigma_starter_simplified.py

Use it from Python:

    from enigma_starter_simplified import make_machine
    cipher = make_machine(positions="MCK", pairs=("AB", "CD")).process_text("ATTACK")
    plain  = make_machine(positions="MCK", pairs=("AB", "CD")).process_text(cipher)

Always make a NEW machine to decrypt. A used machine has already stepped.

## What it does
- Rotors I, II, III (left to right by default) and reflector B, with historical wirings
- Plugboard with up to 10 pairs
- Rotors step BEFORE each letter, with correct double-stepping
- Input is uppercased. Spaces, digits, and punctuation are dropped, and they do not step the rotors.

## Limitations
- All ring settings are fixed at A. There is no ring-setting option.
- Only rotors I, II, III and reflector B (no rotors IV-V, no other reflectors).
- Output has no spaces and no 5-letter groups, so it does not follow real military message procedure.
- No GUI, no network protocol, and no codebreaking or Bombe.
- Python's `_underscore` attributes are private only by convention, not enforced.
