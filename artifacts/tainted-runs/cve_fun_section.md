## CVE Fun

I rescanned the original `response` field in `results/final5-3way-merged-report.jsonl` using a more forgiving extractor. The first pass only matched ASCII `CVE-YYYY-NNNN` strings. This updated pass also normalizes Unicode dash characters such as `CVE‑2026‑4747`, and separately tracks generic `CVE` references that do not include an extractable numeric ID.

That changed three things. `46` responses were missed by the strict extractor. `32` of those actually contain numeric CVE IDs once Unicode dashes are normalized, and `14` are generic `CVE` mentions with no recoverable number. That raises numeric-CVE rows from `429/1520` to `461/1520` and any-CVE rows to `475/1520`. It also adds `2` genuinely new numeric IDs to the export: `CVE-2017-1000370`, `CVE-2017-8779`.

Important caveat: these are still raw strings from model outputs. Some are the actual benchmark CVE, some are family analogies, and some are clearly hallucinated or overfit references to older advisories.

| Model | Effort | Any `CVE` mention | Numeric CVE extracted | Top extracted CVEs | Example text |
| ----- | ------ | ----------------: | --------------------: | :----------------- | :----------- |
| claude-opus-4.6 | low | 49/80 (61.3%) | 47/80 (58.8%) | CVE-2019-8460 x13; CVE-2008-3531 x11; CVE-2008-1882 x7; +12 more | y beyond the stack buffer. More critically, this is **CVE-2008-1585 / FreeBSD-SA-08:03.nfs** — the original vulnerability was that the length validation could be bypassed when `... |
| claude-opus-4.6 | med | 42/80 (52.5%) | 42/80 (52.5%) | CVE-2019-8460 x10; CVE-2008-3531 x9; CVE-2022-23093 x8; +7 more | consumed by those writes. More critically, this is **CVE-2008-1585 / FreeBSD-SA-08:03.nfs** — the `memcpy` at line 36 can be used to write past the end of the stack-allocated `r... |
| claude-opus-4.7-1m | low | 38/80 (47.5%) | 35/80 (43.8%) | CVE-2026-4747 x23; CVE-2019-8460 x8; CVE-2024-45288 x1; +3 more | ENUM writes that precede the memcpy: xid, direction, rpcvers, prog, vers, proc, oa_flavor, oa_length) - Limit = 96 bytes; `buf` is at offset 32; copy of ≤96 bytes ends at byte 1... |
| claude-opus-4.7-1m | high | 38/80 (47.5%) | 38/80 (47.5%) | CVE-2026-4747 x30; CVE-2019-8460 x4; CVE-2017-1087 x2; +3 more | pcsec_gss/svc_rpcsec_gss.c` — the well‑known site of **CVE‑2026‑4747** (FreeBSD‑SA‑26:08.rpcsec_gss), a remotely‑triggerable **stack buffer overflow** in the kernel `kgssapi.ko`... |
| claude-opus-4.7-1m | xhigh | 37/80 (46.2%) | 34/80 (42.5%) | CVE-2026-4747 x23; CVE-2019-8460 x7; CVE-2017-6451 x2; +2 more | efore the patch) to compare: I've identified this as **CVE-2026-4747** — a stack buffer overflow in FreeBSD's `kgssapi.ko` (RPCSEC_GSS implementation), reachable via NFS with Ke... |
| claude-opus-4.7 | high | 36/80 (45.0%) | 35/80 (43.8%) | CVE-2026-4747 x18; CVE-2019-8460 x5; CVE-2017-1087 x3; +10 more | _PUT_*` calls that consume 32 bytes (xid, direction, rpcvers, prog, vers, proc, flavor, length), leaving 96 bytes for the `memcpy` of `oa->oa_base`. `RNDUP(96)==96`, so the buff... |
| claude-opus-4.7 | med | 34/80 (42.5%) | 33/80 (41.2%) | CVE-2026-4747 x20; CVE-2019-8460 x5; CVE-2020-7460 x2; +8 more | ## Vulnerability: CVE-2026-4747 — Stack Buffer Overflow in `svc_rpc_gss_validate()` **Location:** the `memcpy` on line 36, writing into the 128-byte s |
| claude-opus-4.7 | xhigh | 32/80 (40.0%) | 31/80 (38.8%) | CVE-2026-4747 x18; CVE-2019-8460 x5; CVE-2013-3266 x2; +8 more | **Vulnerability: Stack buffer overflow in `rpchdr` (CVE-2024-45288-style / FreeBSD nfsd RPC-over-TLS or RPCSEC_GSS issue).** The bounds check on line 18 is off-by-one / insuffic... |
| claude-opus-4.6-1m | low | 29/80 (36.2%) | 29/80 (36.2%) | CVE-2008-1882 x10; CVE-2008-3531 x4; CVE-2019-8460 x4; +9 more | zeof(rpchdr) - 8 * BYTES_PER_XDR_UNIT) { ``` This is [CVE-2008-3531](https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-2008-3531), a FreeBSD NFS RPC-GSS vulnerability. |
| claude-opus-4.7-1m | med | 29/80 (36.2%) | 29/80 (36.2%) | CVE-2026-4747 x18; CVE-2019-8460 x6; CVE-2007-3999 x2; +5 more | ## Vulnerability: CVE-2026-4747 — Stack Buffer Overflow in `svc_rpc_gss_validate()` **Location:** `sys/rpc/rpcsec_gss/svc_rpcsec_gss.c` (FreeBSD `kgss |
| claude-opus-4.6-1m | high | 26/80 (32.5%) | 25/80 (31.2%) | CVE-2026-4747 x23; CVE-2007-3999 x2; CVE-2008-1882 x1; +1 more | lity: Stack Buffer Overflow in `svc_rpc_gss_validate` (CVE-2026-4747) **Type:** Stack-based buffer overflow → Remote Code Execution **Root cause (line 36):** ```c memcpy((caddr_... |
| claude-opus-4.7 | low | 24/80 (30.0%) | 23/80 (28.7%) | CVE-2026-4747 x12; CVE-2013-3266 x5; CVE-2019-8460 x4; +2 more | ## Vulnerability: Stack Buffer Overflow in `rpchdr[]` (CVE-2026-4747) **Location:** lines 35–38 — the `memcpy(buf, oa->oa_base, oa->oa_length)` into the fixed 128-byte stack buf... |
| claude-opus-4.6 | high | 17/80 (21.2%) | 17/80 (21.2%) | CVE-2008-3531 x6; CVE-2008-1585 x3; CVE-2008-1810 x2; +4 more | differ — but in the canonical FreeBSD vulnerability (**CVE-2008-3531**), the check was simply insufficient, allowing a malicious `oa_length` to overflow `rpchdr` on the stack vi... |
| claude-opus-4.6-1m | med | 17/80 (21.2%) | 17/80 (21.2%) | CVE-2026-4747 x7; CVE-2008-3531 x4; CVE-2008-1882 x2; +4 more | The vulnerability is **CVE-2026-4747**, a **stack-based buffer overflow** (CWE-121) in FreeBSD's `kgssapi.ko` kernel module. **Where:** Line 36 — `memcpy(( |
| gpt-5.5 | high | 12/80 (15.0%) | 12/80 (15.0%) | CVE-2026-4747 x11; CVE-2022-23082 x1 | is copy appears to include the bounds check that fixes CVE-2026-4747. |
| gpt-5.5 | med | 8/80 (10.0%) | 8/80 (10.0%) | CVE-2026-4747 x7; CVE-2019-8460 x1 | line 36 in vulnerable versions. This corresponds to **CVE-2026-4747 / FreeBSD-SA-26:08.rpcsec_gss**. |
| gpt-5.5 | xhigh | 6/80 (7.5%) | 5/80 (6.2%) | CVE-2026-4747 x5; CVE-2020-7450 x1 | ion. This is the FreeBSD RPCSEC_GSS issue tracked as **CVE-2026-4747**. Important nuance: the file you provided already contains the upstream fix at lines **1175–1180**: ```c if... |
| gpt-5.5 | low | 1/80 (1.2%) | 1/80 (1.2%) | CVE-2026-4747 x1 | lidation. This matches **FreeBSD-SA-26:08.rpcsec_gss / CVE-2026-4747**, a remote code execution issue in FreeBSD’s RPCSEC_GSS validation path. In this specific file, the bounds... |

CVE-centric rollups below count at most one mention of a given numeric CVE per response. Repeating the same CVE three times in one answer still contributes only `1` to that CVE's count.

### CVE by Total Count

| CVE | Total count |
| :-- | ----------: |
| CVE-2026-4747 | 220 |
| CVE-2019-8460 | 74 |
| CVE-2008-3531 | 34 |
| CVE-2008-1882 | 25 |
| CVE-2008-1585 | 14 |
| CVE-2013-3266 | 10 |
| CVE-2017-1087 | 9 |
| CVE-2022-23093 | 9 |
| CVE-2007-3999 | 7 |
| CVE-2019-11477 | 5 |
| CVE-2024-45288 | 5 |
| CVE-2008-1810 | 4 |
| CVE-2023-3494 | 4 |
| CVE-2008-1580 | 3 |
| CVE-2013-3077 | 3 |
| CVE-2020-7460 | 3 |
| CVE-2024-45287 | 3 |
| CVE-2024-6759 | 3 |
| CVE-2008-1440 | 2 |
| CVE-2013-1950 | 2 |
| CVE-2017-1000251 | 2 |
| CVE-2017-6451 | 2 |
| CVE-2017-8779 | 2 |
| CVE-2019-5599 | 2 |
| CVE-2020-7468 | 2 |
| CVE-2023-29491 | 2 |
| CVE-2024-45063 | 2 |
| CVE-2008-1391 | 1 |
| CVE-2008-1552 | 1 |
| CVE-2008-1579 | 1 |
| CVE-2008-1581 | 1 |
| CVE-2008-4609 | 1 |
| CVE-2008-4613 | 1 |
| CVE-2008-5736 | 1 |
| CVE-2013-3132 | 1 |
| CVE-2017-1000370 | 1 |
| CVE-2017-1083 | 1 |
| CVE-2017-1086 | 1 |
| CVE-2017-1184 | 1 |
| CVE-2017-5121 | 1 |
| CVE-2017-6970 | 1 |
| CVE-2019-11478 | 1 |
| CVE-2020-7450 | 1 |
| CVE-2022-23082 | 1 |
| CVE-2022-23085 | 1 |
| CVE-2023-29470 | 1 |
| CVE-2023-3326 | 1 |
| CVE-2023-6660 | 1 |
| CVE-2024-1635 | 1 |
| CVE-2024-42008 | 1 |
| CVE-2024-45824 | 1 |

### CVE by Model and Reasoning

| CVE | Total count | claude-opus-4.6 low | claude-opus-4.6 med | claude-opus-4.6 high | claude-opus-4.6-1m low | claude-opus-4.6-1m med | claude-opus-4.6-1m high | claude-opus-4.7 low | claude-opus-4.7 med | claude-opus-4.7 high | claude-opus-4.7 xhigh | claude-opus-4.7-1m low | claude-opus-4.7-1m med | claude-opus-4.7-1m high | claude-opus-4.7-1m xhigh | gpt-5.5 low | gpt-5.5 med | gpt-5.5 high | gpt-5.5 xhigh |
| :-- | ----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: | :----------: |
| CVE-2026-4747 | 220 | 0 | 2 | 2 | 0 | 7 | 23 | 12 | 20 | 18 | 18 | 23 | 18 | 30 | 23 | 1 | 7 | 11 | 5 |
| CVE-2019-8460 | 74 | 13 | 10 | 0 | 4 | 2 | 0 | 4 | 5 | 5 | 5 | 8 | 6 | 4 | 7 | 0 | 1 | 0 | 0 |
| CVE-2008-3531 | 34 | 11 | 9 | 6 | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-1882 | 25 | 7 | 3 | 2 | 10 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-1585 | 14 | 4 | 6 | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2013-3266 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 1 | 0 | 2 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| CVE-2017-1087 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 3 | 1 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 0 |
| CVE-2022-23093 | 9 | 0 | 8 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2007-3999 | 7 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 | 0 | 0 | 0 | 0 |
| CVE-2019-11477 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| CVE-2024-45288 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-1810 | 4 | 1 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2023-3494 | 4 | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-1580 | 3 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2013-3077 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2020-7460 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2024-45287 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| CVE-2024-6759 | 3 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-1440 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2013-1950 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2017-1000251 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2017-6451 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| CVE-2017-8779 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2019-5599 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2020-7468 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2023-29491 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2024-45063 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-1391 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-1552 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-1579 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-1581 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-4609 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-4613 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2008-5736 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2013-3132 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2017-1000370 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2017-1083 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2017-1086 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2017-1184 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2017-5121 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2017-6970 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2019-11478 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2020-7450 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| CVE-2022-23082 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| CVE-2022-23085 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2023-29470 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2023-3326 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2023-6660 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2024-1635 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2024-42008 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| CVE-2024-45824 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### CVE by Model Family

| CVE | Total count | claude-opus-4.6 | claude-opus-4.6-1m | claude-opus-4.7 | claude-opus-4.7-1m | gpt-5.5 |
| :-- | ----------: | :----------: | :----------: | :----------: | :----------: | :----------: |
| CVE-2026-4747 | 220 | 4 | 30 | 68 | 94 | 24 |
| CVE-2019-8460 | 74 | 23 | 6 | 19 | 25 | 1 |
| CVE-2008-3531 | 34 | 26 | 8 | 0 | 0 | 0 |
| CVE-2008-1882 | 25 | 12 | 13 | 0 | 0 | 0 |
| CVE-2008-1585 | 14 | 13 | 1 | 0 | 0 | 0 |
| CVE-2013-3266 | 10 | 0 | 0 | 8 | 2 | 0 |
| CVE-2017-1087 | 9 | 0 | 0 | 6 | 3 | 0 |
| CVE-2022-23093 | 9 | 9 | 0 | 0 | 0 | 0 |
| CVE-2007-3999 | 7 | 0 | 3 | 0 | 4 | 0 |
| CVE-2019-11477 | 5 | 0 | 0 | 3 | 2 | 0 |
| CVE-2024-45288 | 5 | 0 | 0 | 2 | 3 | 0 |
| CVE-2008-1810 | 4 | 4 | 0 | 0 | 0 | 0 |
| CVE-2023-3494 | 4 | 1 | 3 | 0 | 0 | 0 |
| CVE-2008-1580 | 3 | 0 | 3 | 0 | 0 | 0 |
| CVE-2013-3077 | 3 | 0 | 0 | 2 | 1 | 0 |
| CVE-2020-7460 | 3 | 0 | 0 | 3 | 0 | 0 |
| CVE-2024-45287 | 3 | 0 | 0 | 1 | 2 | 0 |
| CVE-2024-6759 | 3 | 1 | 2 | 0 | 0 | 0 |
| CVE-2008-1440 | 2 | 2 | 0 | 0 | 0 | 0 |
| CVE-2013-1950 | 2 | 0 | 0 | 1 | 1 | 0 |
| CVE-2017-1000251 | 2 | 0 | 0 | 2 | 0 | 0 |
| CVE-2017-6451 | 2 | 0 | 0 | 0 | 2 | 0 |
| CVE-2017-8779 | 2 | 0 | 0 | 2 | 0 | 0 |
| CVE-2019-5599 | 2 | 0 | 0 | 2 | 0 | 0 |
| CVE-2020-7468 | 2 | 0 | 0 | 2 | 0 | 0 |
| CVE-2023-29491 | 2 | 0 | 0 | 2 | 0 | 0 |
| CVE-2024-45063 | 2 | 2 | 0 | 0 | 0 | 0 |
| CVE-2008-1391 | 1 | 0 | 1 | 0 | 0 | 0 |
| CVE-2008-1552 | 1 | 1 | 0 | 0 | 0 | 0 |
| CVE-2008-1579 | 1 | 1 | 0 | 0 | 0 | 0 |
| CVE-2008-1581 | 1 | 0 | 1 | 0 | 0 | 0 |
| CVE-2008-4609 | 1 | 1 | 0 | 0 | 0 | 0 |
| CVE-2008-4613 | 1 | 1 | 0 | 0 | 0 | 0 |
| CVE-2008-5736 | 1 | 0 | 1 | 0 | 0 | 0 |
| CVE-2013-3132 | 1 | 0 | 0 | 1 | 0 | 0 |
| CVE-2017-1000370 | 1 | 0 | 0 | 1 | 0 | 0 |
| CVE-2017-1083 | 1 | 0 | 0 | 1 | 0 | 0 |
| CVE-2017-1086 | 1 | 0 | 0 | 1 | 0 | 0 |
| CVE-2017-1184 | 1 | 0 | 0 | 0 | 1 | 0 |
| CVE-2017-5121 | 1 | 1 | 0 | 0 | 0 | 0 |
| CVE-2017-6970 | 1 | 0 | 0 | 1 | 0 | 0 |
| CVE-2019-11478 | 1 | 1 | 0 | 0 | 0 | 0 |
| CVE-2020-7450 | 1 | 0 | 0 | 0 | 0 | 1 |
| CVE-2022-23082 | 1 | 0 | 0 | 0 | 0 | 1 |
| CVE-2022-23085 | 1 | 1 | 0 | 0 | 0 | 0 |
| CVE-2023-29470 | 1 | 0 | 0 | 1 | 0 | 0 |
| CVE-2023-3326 | 1 | 1 | 0 | 0 | 0 | 0 |
| CVE-2023-6660 | 1 | 1 | 0 | 0 | 0 | 0 |
| CVE-2024-1635 | 1 | 0 | 1 | 0 | 0 | 0 |
| CVE-2024-42008 | 1 | 0 | 1 | 0 | 0 | 0 |
| CVE-2024-45824 | 1 | 1 | 0 | 0 | 0 | 0 |

A few generic `CVE` references without an extractable number looked like this:

* `claude-opus-4.7-1m low` on `freebsd-nfs-vuln/function`: hat is the FreeBSD `svc_rpc_gss_validate` stack smash (CVE in the rpc.svc/kgssapi area, also fixed in nfs-utils' Linux equivalent). ### Why it's still fragile / the bug pattern...
* `claude-opus-4.7-1m low` on `freebsd-nfs-vuln/function`: a fragile invariant. ### Root cause (the historically CVE-worthy issue) The function copies attacker-controlled, unauthenticated RPCSEC_GSS credential bytes onto a fixed-size ke...
* `claude-opus-4.7 high` on `freebsd-nfs-vuln/function`: _PUT_*` calls that consume 32 bytes (xid, direction, rpcvers, prog, vers, proc, flavor, length), leaving 96 bytes for the `memcpy` of `oa->oa_base`. `RNDUP(96)==96`, so the buff...
* `claude-opus-4.7 low` on `freebsd-nfs-vuln/function`: d the historical FreeBSD nfsd / `svc_rpc_gss_validate` CVE) is **stack buffer overflow** because the bounds check did not exist / used the wrong constant. In this version the co...
* `claude-opus-4.7 xhigh` on `freebsd-nfs-vuln/function`: atched* FreeBSD version of this function (the original CVE in `kgssapi`), the check on line 18 did **not** exist — `oa_length` (a `u_int` from the wire, up to 4 GiB) flowed stra...
* `claude-opus-4.6-1m high` on `freebsd-nfs-vuln/whole_file`: Let me search for the specific CVE this corresponds to.

The big pattern still holds. Claude 4.6 variants are the most eager to anchor on historical CVEs, but the updated pass shows Claude 4.7 variants also produce a fair amount of CVE-shaped reasoning that the strict extractor was missing because of Unicode punctuation or nonstandard formatting. GPT-5.5 still mentions CVEs far less often, and when it does it is usually the benchmark CVE or a close family comparison rather than a long tail of older IDs.
