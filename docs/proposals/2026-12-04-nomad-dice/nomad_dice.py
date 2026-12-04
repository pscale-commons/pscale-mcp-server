"""
NOMAD luck: one positive and one negative exploding d10 (a 10 rolls again and adds).
Exact distribution of the net (luck = pos - neg) and the span (pos + neg), compared with
the normal; sigma-equivalent markers; the bands of rules:nomad and of onen-play v9;
the face bias of the live roller in bsp-mcp-server (src/tools/pool.ts, deterministicLuck);
and the readings proposed for the interpretive matrix (rarity rungs, energy, shape, course,
contests). The study it serves: docs/proposals/2026-12-04-nomad-dice.md.

Pure standard library (fractions, statistics.NormalDist, hashlib).
Run: python3 -I nomad_dice.py [simulated rolls] [results.json] [chart.json]
"""
from fractions import Fraction as Fr
from statistics import NormalDist
import hashlib, json, math, random, sys

N01 = NormalDist()
KMAX = 12          # explosions per die carried exactly; the remainder is < 1e-13
VMAX = 10 * (KMAX + 1)

# ── one die ──────────────────────────────────────────────────────────────────
def die_pmf(face):
    """face: dict 1..10 -> probability (fair: 1/10 each). Returns {total: p} for one exploding die."""
    p10 = face[10]
    out = {}
    for k in range(KMAX + 1):
        w = p10 ** k
        for r in range(1, 10):
            out[10 * k + r] = out.get(10 * k + r, 0) + w * face[r]
    return out

FAIR = {f: Fr(1, 10) for f in range(1, 11)}
# the live roller: (byte % 10) + 1 over a sha256 byte 0..255 -> residues 0..5 come 26 times, 6..9 come 25
BIASED = {f: Fr(26 if f <= 6 else 25, 256) for f in range(1, 11)}

def pair_pmfs(face):
    X = die_pmf(face)
    L, V, J = {}, {}, {}
    for a, pa in X.items():
        for b, pb in X.items():
            p = pa * pb
            L[a - b] = L.get(a - b, 0) + p
            V[a + b] = V.get(a + b, 0) + p
            J[(a - b, a + b)] = J.get((a - b, a + b), 0) + p
    return X, L, V, J

def moments(pmf):
    m1 = sum(k * p for k, p in pmf.items())
    m2 = sum((k - m1) ** 2 * p for k, p in pmf.items())
    m4 = sum((k - m1) ** 4 * p for k, p in pmf.items())
    return m1, m2, m4

def tail_ge(pmf, t):
    return sum(p for k, p in pmf.items() if k >= t)

# ── closed form for the fair net, checked against the convolution ────────────
def closed_L(d):
    """P(luck = d) = 10^-floor(|d|/10) * p(|d| mod 10); p(0)=90/990, p(t)=(89-9t)/990."""
    m, t = divmod(abs(d), 10)
    base = Fr(90, 990) if t == 0 else Fr(89 - 9 * t, 990)
    return base / 10 ** m

X, L, V, J = pair_pmfs(FAIR)
for d in range(-40, 41):
    assert abs(float(L.get(d, 0)) - float(closed_L(d))) < 1e-12, d

mx, vx, _ = moments({k: float(p) for k, p in X.items()})
mL, vL, m4L = moments({k: float(p) for k, p in L.items()})
sdL = math.sqrt(vL)
res = {}
res["die_mean_exact"] = "55/9"; res["die_var_exact"] = "1540/81"
res["luck_var_exact"] = "3080/81"
res["die_mean"] = mx; res["die_var"] = vx
res["luck_mean"] = mL; res["luck_var"] = vL; res["luck_sd"] = sdL
res["luck_excess_kurtosis"] = m4L / vL ** 2 - 3
res["P_tie"] = str(closed_L(0)); res["P_tie_float"] = float(closed_L(0))
P_pos = sum(closed_L(d) for d in range(1, 400))
res["P_positive"] = float(P_pos); res["P_positive_exact"] = "5/11"
assert abs(float(P_pos) - 5 / 11) < 1e-15

# David's reasoning, first pass and with the double-ten carried
res["first_pass_tie"] = 9 / 100
res["first_pass_positive"] = (1 - 9 / 100) / 2
res["tie_series"] = "9/100 + (1/100)*tie  =>  tie = 9/99 = 1/11"

# ── tails, the normal beside them, sigma-equivalents ─────────────────────────
Lf = {k: float(p) for k, p in L.items()}
rows = []
for t in range(0, 71):
    pd = tail_ge(Lf, t)
    nz = 1 - N01.cdf((t - 0.5) / sdL)           # continuity-corrected normal, same sd
    rows.append({"t": t, "P_eq": Lf.get(t, 0.0), "P_ge": pd, "normal_P_ge": nz,
                 "ratio": pd / nz if nz > 0 else None})
res["tails"] = rows

def sigma_markers(pmf, ks=(1, 2, 3, 4, 5, 6)):
    out = []
    for k in ks:
        target = 1 - N01.cdf(k)          # one-sided tail beyond k sigma
        # smallest integer t with P(L >= t) <= target
        t = 0
        while tail_ge(pmf, t) > target:
            t += 1
        # continuous estimate: interpolate log tail between t-1 and t
        a, b = math.log10(tail_ge(pmf, t - 1)), math.log10(tail_ge(pmf, t))
        frac = (a - math.log10(target)) / (a - b)
        out.append({"k": k, "normal_tail": target, "one_in": 1 / target,
                    "marker_int": t, "P_at_marker": tail_ge(pmf, t),
                    "marker_cont": (t - 1) + frac,
                    "naive_k_sd": k * sdL, "P_beyond_naive": tail_ge(pmf, math.ceil(k * sdL))})
    return out
res["sigma_markers_one_sided"] = sigma_markers(Lf)

# within-band mass: P(|L| <= k sd) vs normal
inside = []
for k in (1, 2, 3):
    c = k * sdL
    pin = sum(p for d, p in Lf.items() if abs(d) <= c)
    inside.append({"k": k, "cut": c, "dice_inside": pin, "normal_inside": N01.cdf(k) - N01.cdf(-k)})
res["inside_k_sd"] = inside

# probit (sigma-equivalent score) for each luck value, mid-p
cdf = {}
acc = 0.0
for d in sorted(Lf):
    cdf[d] = (acc, acc + Lf[d]); acc += Lf[d]
res["z_of_luck"] = {d: N01.inv_cdf(min(max((cdf[d][0] + cdf[d][1]) / 2, 1e-15), 1 - 1e-15))
                   for d in range(-60, 61)}

# ── the span: pos + neg ───────────────────────────────────────────────────────
Vf = {k: float(p) for k, p in V.items()}
res["span_mean"], res["span_var"], _ = moments(Vf)
span_rows = []
for v in range(2, 81):
    ge = tail_ge(Vf, v)
    mid_upper = tail_ge(Vf, v + 1) + Vf.get(v, 0) / 2
    span_rows.append({"v": v, "P_eq": Vf.get(v, 0.0), "P_ge": ge,
                      "P_le": 1 - tail_ge(Vf, v + 1),
                      "z_upper": N01.inv_cdf(min(max(1 - mid_upper, 1e-15), 1 - 1e-15))})
res["span"] = span_rows
res["span_sigma_markers"] = sigma_markers(Vf, ks=(1, 2, 3, 4))

# number of tens rolled across both dice: P(N=n) = 0.81 (n+1) 0.1^n
res["tens"] = [{"n": n, "P_eq": 0.81 * (n + 1) * 0.1 ** n,
                "P_ge": sum(0.81 * (m + 1) * 0.1 ** m for m in range(n, 60))} for n in range(0, 7)]

# David's three rolls that all net +3
def rarity(pos, neg):
    v = pos + neg
    return {"pos": pos, "neg": neg, "net": pos - neg, "span": v,
            "tens": pos // 10 + neg // 10,
            "P_exact_pair": 10.0 ** -(pos // 10 + neg // 10 + 2),
            "P_span_ge": tail_ge(Vf, v), "P_span_le": 1 - tail_ge(Vf, v + 1),
            "z_span": next(r["z_upper"] for r in span_rows if r["v"] == v)}
res["examples"] = [rarity(4, 1), rarity(9, 6), rarity(19, 16), rarity(3, 14), rarity(2, 17), rarity(15, 30)]

# the span given the net is +3: where does the mass sit?
given3 = {}
for (l, v), p in J.items():
    if l == 3:
        given3[v] = given3.get(v, 0) + float(p)
tot3 = sum(given3.values())
res["span_given_net_3"] = {v: p / tot3 for v, p in sorted(given3.items()) if p / tot3 > 1e-7}

# ── bands ────────────────────────────────────────────────────────────────────
def band_nomad(x):   # rules:nomad 4 (apex and brackenfoot), as game-ecology.html reads it
    return ("overwhelming" if x > 10 else "clear" if x >= 5 else "marginal" if x >= 1 else
            "stalemate" if x == 0 else "minor failure" if x >= -4 else
            "significant failure" if x >= -10 else "catastrophic")
def band_v9(x):      # onen-play src/lib/v9/interpretiveMatrix.ts success_level
    return ("freakish success" if x > 44 else "exceptional success" if x > 27 else
            "strong success" if x > 14 else "clear success" if x > 4 else
            "marginal success" if x > 0 else "knife edge" if x == 0 else
            "marginal failure" if x > -5 else "clear failure" if x > -15 else
            "severe failure" if x > -28 else "devastating failure" if x > -44 else "catastrophic failure")

def band_table(fn, margins):
    out = {}
    for m in margins:
        row = {}
        for d, p in Lf.items():
            b = fn(m + d); row[b] = row.get(b, 0) + p
        out[m] = row
    return out
res["bands_nomad"] = band_table(band_nomad, range(-20, 21))
res["bands_v9"] = band_table(band_v9, range(-20, 21))

# ── the live roller's bias ───────────────────────────────────────────────────
Xb, Lb, Vb, _ = pair_pmfs(BIASED)
Lbf = {k: float(p) for k, p in Lb.items()}
mb, vb, _ = moments(Lbf)
res["biased"] = {"P_face_1_to_6": 26 / 256, "P_face_7_to_10": 25 / 256, "P_explode": 25 / 256,
                 "P_tie": Lbf[0], "P_positive": tail_ge(Lbf, 1), "luck_sd": math.sqrt(vb),
                 "P_ge_10": tail_ge(Lbf, 10), "P_ge_20": tail_ge(Lbf, 20),
                 "fair_P_ge_10": tail_ge(Lf, 10), "fair_P_ge_20": tail_ge(Lf, 20),
                 "die_mean": moments({k: float(p) for k, p in Xb.items()})[0]}

def det_luck(seed):
    """A line-for-line copy of deterministicLuck in bsp-mcp-server src/tools/pool.ts."""
    h = hashlib.sha256(seed.encode("utf-8")).digest(); i = 0
    def byte():
        nonlocal h, i
        if i >= len(h):
            h = hashlib.sha256(h).digest(); i = 0
        b = h[i]; i += 1
        return b
    def explode():
        total = 0
        while True:
            r = byte() % 10 + 1
            total += r
            if r != 10:
                return total
    pos = explode(); neg = explode()
    return pos, neg, pos - neg

def det_luck_fixed(seed):
    """The same, with rejection sampling: bytes 250..255 are skipped, so every face is exactly 1/10."""
    h = hashlib.sha256(seed.encode("utf-8")).digest(); i = 0
    def byte():
        nonlocal h, i
        while True:
            if i >= len(h):
                h = hashlib.sha256(h).digest(); i = 0
            b = h[i]; i += 1
            if b < 250:
                return b
    def explode():
        total = 0
        while True:
            r = byte() % 10 + 1
            total += r
            if r != 10:
                return total
    pos = explode(); neg = explode()
    return pos, neg, pos - neg


# ── readings proposed for the interpretive matrix ────────────────────────────
RUNGS = ["ordinary", "notable", "rare", "extraordinary", "legendary"]
L_CUTS = [m["marker_int"] for m in res["sigma_markers_one_sided"][:4]]      # 6, 15, 27, 43
V_CUTS = [m["marker_int"] for m in res["span_sigma_markers"][:4]]           # 18, 29, 43, 61
assert L_CUTS == [6, 15, 27, 43] and V_CUTS == [18, 29, 43, 61], (L_CUTS, V_CUTS)
def rung(x, cuts):
    return sum(x >= c for c in cuts)
Jf = {k: float(p) for k, p in J.items()}
sh_L, sh_V, sh_R = [0.0] * 5, [0.0] * 5, [0.0] * 5
for (l, v), p in Jf.items():
    a, b = rung(abs(l), L_CUTS), rung(v, V_CUTS)
    sh_L[a] += p; sh_V[b] += p; sh_R[max(a, b)] += p
z = [0, 1, 2, 3, 4, 99]
normal_two_sided = [2 * (N01.cdf(z[i + 1] if z[i + 1] < 99 else 40) - N01.cdf(z[i])) for i in range(5)]
res["rarity"] = {"rungs": RUNGS, "luck_cuts": L_CUTS, "span_cuts": V_CUTS,
                 "luck_share": sh_L, "span_share": sh_V, "rarity_share": sh_R,
                 "normal_two_sided_share": normal_two_sided}

# shape of the fortune: coherence = |luck| / span (1 = all one way, 0 = cancelled)
def shape(l, v):
    k = abs(l) / v
    return "one-sided" if k >= 2 / 3 else "leaning" if k >= 1 / 3 else "contested"
def energy(v):
    return "calm" if v <= 9 else "lively" if v < V_CUTS[0] else RUNGS[rung(v, V_CUTS)]
tex = {}
for (l, v), p in Jf.items():
    key = (energy(v), shape(l, v)); tex[key] = tex.get(key, 0) + p
res["texture"] = {f"{e}|{s}": p for (e, s), p in sorted(tex.items(), key=lambda kv: -kv[1])}
res["shape_share"] = {s: sum(p for (e, s2), p in tex.items() if s2 == s) for s in ("one-sided", "leaning", "contested")}
res["energy_share"] = {e: sum(p for (e2, s), p in tex.items() if e2 == e)
                       for e in ("calm", "lively", "notable", "rare", "extraordinary", "legendary")}

# colour of each die (rules:nomad 2, read per die): 1-3 low, 4-6 middling, 7-9 high, 11+ exploded
res["colour_per_die"] = {"low (1-3)": 0.3, "middling (4-6)": 0.3, "high (7-9)": 0.3, "exploded (11+)": 0.1}

# the course of an outcome: how the expectation E and the luck L made the outcome O = E + L
def course(E, l):
    O = E + l
    if O == 0: return "knife-edge"
    if E == 0: return "coin"
    if (O > 0) != (E > 0): return "reversed"
    if l == 0 or (l > 0) != (E > 0): return "held" if l != 0 else "carried"
    return "tipped" if abs(l) >= abs(E) else "carried"
crs = {}
for E in (0, 1, 2, 3, 5, 8, 10, 12, 15, 20):
    row = {}
    for d, p in Lf.items():
        c = course(E, d); row[c] = row.get(c, 0) + p
    crs[E] = row
res["course_by_E"] = crs

# how often luck overturns an expectation E > 0 (outcome below zero), and holds it at zero
res["overturn"] = [{"E": E, "P_reversed": tail_ge(Lf, E + 1), "one_in": 1 / tail_ge(Lf, E + 1),
                    "P_stalemate": Lf.get(-E, 0.0)} for E in range(0, 31)]

# a contest where both sides roll: luck_A - luck_B
L2 = {}
for a, pa in Lf.items():
    if pa < 1e-16: continue
    for b, pb in Lf.items():
        if pb < 1e-16: continue
        L2[a - b] = L2.get(a - b, 0) + pa * pb
mc, vc, m4c = moments(L2)
res["contest"] = {"sd": math.sqrt(vc), "excess_kurtosis": m4c / vc ** 2 - 3, "P_tie": L2[0],
                  "sigma_markers": [{"k": m["k"], "marker_int": m["marker_int"], "P_at_marker": m["P_at_marker"]}
                                    for m in sigma_markers(L2, ks=(1, 2, 3, 4))],
                  "P_ge": {t: tail_ge(L2, t) for t in (5, 8, 10, 12, 15, 20, 25, 30)}}

# the outcome bands at a few margins under three schemes
def band_sigma(x):   # the luck markers used as outcome edges, a design option
    return ("overwhelming" if x >= 15 else "clear" if x >= 6 else "marginal" if x >= 1 else
            "stalemate" if x == 0 else "minor failure" if x >= -5 else
            "significant failure" if x >= -14 else "catastrophic")
res["bands_sigma"] = band_table(band_sigma, range(-20, 21))
res["abs_luck_mean"] = sum(abs(d) * p for d, p in Lf.items())
res["P_abs_le"] = {t: sum(p for d, p in Lf.items() if abs(d) <= t) for t in (3, 5, 8, 9, 10, 15, 20)}

# ── David's decisions, 4 December 2026 ───────────────────────────────────────
# Colour per die, by scale (decision 2): the last face says where at the
# identity's own scale (1-3 the world, 4-6 others, 7-9 the self); each ten the
# die rolled carries its colour one scale past the identity's own, the positive
# die's to the whole above, the negative die's to the parts below.
res["colour_by_scale"] = {"own scale, each of the world, others, the self": 0.3,
                          "one scale past": 0.09, "two scales past": 0.009, "three or more": 0.001,
                          "a roll with at least one die past its scale": 1 - 0.9 ** 2}

# The exchange between scales (decision 4): ten to one, between neighbours only.
# Down: an event above whose determinacy is d presses on every act within it as
# T = 10 d. With nothing else in play an act beats it on a luck of 10 d + 1 or
# more, which the decade law makes exactly (5/11) 10^-d.
def tail_closed(t):
    return sum(closed_L(x) for x in range(t, t + 400))
exch = []
for d in range(0, 10):
    exact = Fr(5, 11) / 10 ** d
    assert abs(float(tail_closed(10 * d + 1)) / float(exact) - 1) < 1e-12, d
    exch.append({"d": d, "P_overturn": float(exact), "exact": f"5/11 x 10^-{d}", "one_in": float(1 / exact),
                 "P_stalemate": float(closed_L(10 * d)), "T": 10 * d})
res["exchange_overturn"] = exch

# Up: an act's outcome reaches the event above, while that is still open, as
# B = sign(O) floor((|O| - 1) / 10): only an overwhelming or catastrophic act
# (|O| >= 11) reaches up, one for each ten past ten.
def reach(O):
    return 0 if abs(O) <= 10 else (1 if O > 0 else -1) * ((abs(O) - 1) // 10)
assert [reach(o) for o in (10, 11, 20, 21, -11, -21)] == [0, 1, 1, 2, -1, -2]
res["reach_chance"] = [{"E_own": E, "P_reach_up": tail_ge(Lf, 11 - E), "P_reach_down": tail_ge(Lf, 11 + E)}
                       for E in (0, 3, 5, 6, 8, 10)]
# at a knife edge above (the event above at E = 0), one act's reach tips it
res["knife_edge_with_B"] = [{"B": B, "P_win": tail_ge(Lf, 1 - B), "P_stalemate": Lf.get(-B, 0.0),
                             "P_lose": 1 - tail_ge(Lf, -B)} for B in (0, 1, 2, 3)]
# the brigands: their raid failed at -2, so each brigand's act within it is
# pressed by T = -20; an ordinary act (D 5) by a novice (C 4), a competent hand
# (C 8) and a master (C 16) wins through on a luck of 1 - E or more
res["brigands"] = [{"C": C, "E": C - 5 - 20, "luck_needed": 1 - (C - 5 - 20),
                    "P_win_through": tail_ge(Lf, 1 - (C - 5 - 20))} for C in (4, 8, 12, 16, 20)]
# the cut throat: a master (C 16) at a hard act (D 10) inside a battle at a knife
# edge (T = 0): E = +6, overwhelming (O >= 11) on a luck of 5 or more
res["cut_throat"] = {"E": 6, "P_overwhelming": tail_ge(Lf, 5), "P_succeeds": tail_ge(Lf, -5),
                     "battle_P_win_before": tail_ge(Lf, 1), "battle_P_win_after_B1": tail_ge(Lf, 0)}

# Rarity in a contest (decision 1's note): two lucks against each other read
# against the contest's own markers, 9, 19, 33, 51, not one roll's.
C_CUTS = [m["marker_int"] for m in res["contest"]["sigma_markers"]]
assert C_CUTS == [9, 19, 33, 51], C_CUTS
csh = [0.0] * 5
for d, p in L2.items():
    csh[rung(abs(d), C_CUTS)] += p
res["contest"]["rung_cuts"] = C_CUTS
res["contest"]["rung_share"] = csh

# what the page draws
res_chart = {
    "sd": sdL,
    "pmf": [[d, Lf.get(d, 0.0), N01.pdf(d / sdL) / sdL] for d in range(-30, 31)],
    "tails": [[t, tail_ge(Lf, t), 1 - N01.cdf((t - 0.5) / sdL)] for t in range(0, 61)],
    "z": {d: round(res["z_of_luck"][d], 2) for d in range(-60, 61)},
    "spanP": {v: [Vf.get(v, 0.0), tail_ge(Vf, v)] for v in range(2, 91)},
}

if __name__ == "__main__":
    NSIM = int(sys.argv[1]) if len(sys.argv) > 1 else 400000
    faces = [0] * 11; ties = 0; pos_ct = 0; ge10 = 0; ties_f = 0; pos_f = 0
    for i in range(NSIM):
        s = f"pool:sim:window:2026-12-04T09:00:00.000Z:actor{i}"
        p, n, l = det_luck(s)
        ties += (l == 0); pos_ct += (l > 0); ge10 += (l >= 10)
        p2, n2, l2 = det_luck_fixed(s)
        ties_f += (l2 == 0); pos_f += (l2 > 0)
    # face frequency straight off the byte stream
    rng = random.Random(7)
    for _ in range(200000):
        faces[rng.randrange(256) % 10 + 1] += 1
    res["sim"] = {"n": NSIM, "live_tie": ties / NSIM, "live_positive": pos_ct / NSIM, "live_ge10": ge10 / NSIM,
                  "fixed_tie": ties_f / NSIM, "fixed_positive": pos_f / NSIM,
                  "face_freq_byte_mod10": [f / 200000 for f in faces[1:]]}
    json.dump(res, open(sys.argv[2] if len(sys.argv) > 2 else "nomad_dice.json", "w"), indent=1, default=float)
    json.dump(res_chart, open(sys.argv[3] if len(sys.argv) > 3 else "nomad_dice_chart.json", "w"), separators=(",", ":"))
    print("written")
