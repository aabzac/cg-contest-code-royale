"""Helpers shared by the flip estimates."""


def race_flip(v, saved):
    """A lost race flips when the saved HP covers the margin (an equal score goes to player 0)."""
    m = -v["final"] - saved   # their HP less ours after the saving
    return m < 0 or (m == 0 and v["seat"] == 0)
