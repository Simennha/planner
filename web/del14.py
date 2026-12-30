# --- dagene strekkes så tidslinjen alltid fyller bredden
R("D: small ? 31 : Math.max(32, Math.min(64, (bw - 2 * pad) / last))","D: Math.max(small ? 31 : 32, (bw - 2 * pad) / last)")
