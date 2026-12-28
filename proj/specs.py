def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def col(h):
    h = h.lstrip("#")
    return tuple(_lin(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


EXPRS = ["neutral", "happy", "worried", "shock", "sad", "smug", "blink", "grin", "love", "cry", "determined", "sleepy"]

SPECS = {
    "Pip": dict(
        name="Pip", scale=1.0, skin="#F7CBA3", hair="#B8692F", top="#E8AE36", trim="#FFF0D2",
        pants="#8A5B3A", shoes="#5B3A29", iris="#C2782A", outfit="cardigan", hairstyle="messy",
        lantern_side="R", lantern_col="#FFB64D", lantern_w=9, ant="#F7A65E",
        fw=dict(base="#F8B13F", edge="#D2601F", spot=None, ae=0.0, seed=3),
        hw=dict(base="#F6A235", edge="#C9501C", spot="#3A5BC7", ae=0.0, seed=4)),
    "Noa": dict(
        name="Noa", scale=1.07, skin="#F2D4C4", hair="#C9CDEB", top="#33457B", trim="#E9EEFF",
        pants="#7B8199", shoes="#EDEEF6", iris="#38A3B3", outfit="hoodie", hairstyle="swoop",
        lantern_side="L", lantern_col="#FFD98A", lantern_w=5.5, ant="#B7D0FF",
        fw=dict(base="#E3ECFA", edge="#93ABD8", spot=None, ae=0.5, seed=5),
        hw=dict(base="#DCE8F8", edge="#8EA6D6", spot="#7AD3DB", ae=0.55, seed=6)),
    "Ari": dict(
        name="Ari", scale=0.97, skin="#E9B98F", hair="#3B2A24", top="#4FA37A", trim="#E9F7EE",
        pants="#5C4A3A", shoes="#3A3A48", iris="#4A7F3C", outfit="cardigan", hairstyle="swoop",
        lantern_side="R", lantern_col="#FFC470", lantern_w=5, ant="#9AD8B4",
        fw=dict(base="#7FD1A8", edge="#2E8A68", spot=None, ae=0.1, seed=7),
        hw=dict(base="#6CC59A", edge="#287A5A", spot="#E8C14A", ae=0.1, seed=8)),
    "Bo": dict(
        name="Bo", scale=1.02, skin="#F6D3B8", hair="#E8C873", top="#E87FA0", trim="#FFF0F4",
        pants="#6A5C86", shoes="#4A3B5C", iris="#8A5CC2", outfit="cardigan", hairstyle="messy",
        lantern_side="L", lantern_col="#FFB0A0", lantern_w=5, ant="#F6B6CB",
        fw=dict(base="#F4A6C4", edge="#C85A86", spot=None, ae=0.1, seed=9),
        hw=dict(base="#F09ABB", edge="#BC4F7C", spot="#7A5AD0", ae=0.1, seed=10)),
}
