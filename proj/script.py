PIP, NOA = "am_michael", "bm_fable"
YEL = {"light", "forgets", "forty-seventh", "love", "close", "wait", "kidding", "note", "disappears", "remembered", "shared", "stars", "fall", "forgetting"}
SPD = 0.9


def V(id, shot, text, voice=PIP, speed=SPD, gain=0.0, pre=0.05, post=0.25):
    return dict(id=id, shot=shot, text=text, voice=voice, speed=speed, gain=gain, pre=pre, post=post)


def G(id, shot, gap, pre=0.0, post=0.0):
    return dict(id=id, shot=shot, gap=gap, pre=pre, post=post)


SEQ = [
    V("L01", "S01", "In this town, every moth boy gets one light.", pre=0.4, post=0.15),
    V("L02", "S02", "When it goes out, everyone forgets you.", post=0.5),
    V("L03", "S03", "Mine was fine.", post=0.3),
    V("L04", "S04", "Noa's started flickering on Monday.", post=0.3),
    V("L05", "S05", "By Tuesday, his own neighbors asked him who he was.", post=0.5),
    V("L06", "S06", "But I still remembered him.", post=0.35),
    V("L07", "S07", "So I shared my scarf, my honey drops, and every night under my lantern.", post=0.3),
    V("L08", "S08", "He let me count the stars on his wings.", post=0.6),
    V("L09", "S09", "Then I found a note in my pocket.", post=0.5),
    V("L10", "S10", "In my handwriting.", pre=0.15, post=0.6),
    V("L11", "S11", "It said: Don't let him know this is the forty-seventh time.", pre=0.1, post=1.0),
    V("L12", "S12", "I hadn't remembered him.", post=0.5),
    V("L13", "S13", "I kept forgetting him.", post=0.5),
    V("L14", "S14", "And every time, he made me fall in love with him again.", post=0.7),
    V("L15a", "S15", "Don't.", voice=NOA, speed=0.8, gain=-4.0, pre=1.0, post=0.1),
    V("L15b", "S15", "he whispered.", speed=0.85, gain=-3.0, post=0.6),
    V("L16", "S16", "If you give me your light, you're the one who disappears.", voice=NOA, speed=0.88, gain=-2.0, pre=0.4, post=1.3),
    V("L17", "S17", "Wait!", speed=1.05, gain=3.0, pre=0.4, post=3.3),
    G("G18", "S18", 1.0),
    V("L18", "S19", "Turns out one light can be shared.", pre=1.1, post=0.7),
    V("L19", "S20", "You just have to stay close. Very close.", pre=0.4, post=1.1),
    G("G21", "S21", 3.2),
    V("L20", "S22", "Who are you?", pre=0.9, post=1.1),
    V("L21", "S23", "Kidding. Honey drop?", pre=0.1, post=0.4),
    G("G24", "S24", 2.6),
]
