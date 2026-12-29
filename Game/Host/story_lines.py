"""Trusted prompts, understudies and responses for the five new guests."""
GOALS = (
    "protect a tiny knight from attack",
    "help a fairy aim a spell with a wand",
    "carry a mouse safely across the pond in a boat",
    "crown a frog king who likes to hop",
    "get a line of tiny ants across a stream on a bridge",
    "help a hamster curl up for a comfortable nap",
)
QUESTIONS = (
    "How would this protect Sir Pip?",
    "Which end should she aim at the stars?",
    "How does our little captain stay dry?",
    "How will it stay on when His Majesty hops?",
    "How will the last ant get across?",
    "How would you tuck him in for the night?",
)
# An obstacle keeps the question grounded when the prop description is ambiguous.
OBSTACLES = (
    (),
    ("aiming at a distant target", "keeping the spell from going sideways"),
    ("keeping the mouse dry", "staying afloat in waves"),
    ("keeping the crown on during a hop", "leaving the frog's eyes free"),
    ("keeping the marching ants from falling", "reaching the far bank"),
    ("keeping the hamster cosy", "stopping the sleeper from rolling off"),
)
PRAISE = (
    (),
    ("That spell deserves a page in my book!", "Stand back! I recognise that twinkle."),
    ("Make way for Admiral Whiskers!", "I'll meet you on the far bank with a towel."),
    ("A royal solution! Shall I practise my bow?", "Long live the king of the lily pads!"),
    ("Quick, fetch the marching band!", "The last ant sends her thanks!"),
    ("Hush now. I can hear him snoring.", "I'll cancel the morning trumpet."),
)
# Keyed by guest and the actual atlas entry Unity selected for Juniper.
PITCHES = {
    (1,3): ("points", "Which of those points aims the spell?",
            "Each golden point casts a spell. Spin the crown and it rains stars in every direction!"),
    (1,2): ("pages", "How would the fairy aim with those pages?",
            "Fan the pages at the moon. The spells fly off the paper like tiny birds!"),
    (2,1): ("handle", "How can that handle help our captain?",
            "He sits inside the mug and ties a leaf sail to the handle. No wet whiskers!"),
    (2,2): ("cover", "How will the book cover stay afloat?",
            "The cover is a raft. Fold the pages into little sails to catch the breeze!"),
    (3,3): ("points", "What happens to those points when he jumps?",
            "Tie each point to a lily pad with spider silk. The whole crown bounces with him!"),
    (3,2): ("pages", "How will those pages stay on his head?",
            "Fold the pages over his eyes like little straps. Now he can hop and read at once!"),
    (4,2): ("pages", "What keeps the ants on those pages?",
            "We unfold the pages to reach both banks. Every line of print is a marching lane!"),
    (4,1): ("handle", "How can the ants cross on a mug handle?",
            "Turn the mug on its side. The handle makes a little arch from bank to bank!"),
    (5,1): ("handle", "What use is a handle at bedtime?",
            "He curls up inside the mug. Hang it by the handle and rock him to sleep!"),
    (5,2): ("pages", "Can he really sleep on those pages?",
            "He snuggles between the pages. Every page is a blanket with a bedtime story!"),
}
OBJECTS = (
    ("bitten red apple","broad with a bite in one side"),
    ("blue mug","hollow cup with a handle"),
    ("green book","broad with many pages"),
    ("golden crown","round with tall golden points"),
)
