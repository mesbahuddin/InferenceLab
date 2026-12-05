<thinking>
We need to decode.

HFSR = 0x40000000 → bit 30 SETFORCED = escalated fault, meaning a configurable fault (MemManage, BusFault, UsageFault) was escalated to HardFault.

CFSR = 0x00008200. CFSR breakdown: MMFSR bits [7:0], BFSR bits [15:8], UFSR bits [31:16].

0x00008200 → UFSR = 0x0000, BFSR = 0x82, MMFSR = 0x00.

BFSR bits: bit 8 IBITERR, bit 9 PRECISERR, bit 10 IMPRECISERR, bit 11 BFARVALID. 0x82 = 1000 0010 → bit 15 (0x80) = BFARVALID (bit 11 of CFSR = 0x800) set, and bit 9 (0x200) = PRECISERR set. So 0x800 | 0x200 = 0xA00. Hmm, that's 0xA00, not 0x820. Let me recompute: 0x00008200 = 0x8200. Bits: 0x8200 = binary 1000 0010 0000 0000. Bit positions: value 0x8000 = bit 15, 0x0200 = bit 9. So bits 15 and 9 set.

Hmm, bit 15 and bit 9. Bit 9 = PRECISERR (BFSR bit 9 = CFSR bit 9, 0x0200). Bit 15 — in CFSR, bits 16-31 are UFSR. Bit 15 is... BFSR is bits [15:8]. Wait let me get the layout right.

CFSR register (32-bit):
- MMFSR: bits [7:0]
- BFSR: bits [15:8]
- UFSR: bits [31:16]

So BFSR bit 0 = CFSR bit 8 (IBITERR, 0x00000100)... wait no. CFSR bit 8 = 0x00000100. Hmm, 0x00000100 is bit 8. Yes.

BFSR: IBITERR = bit 8 (0x00000100), PRECISERR = bit 9 (0x00000200), IMPRECISERR = bit 10 (0x00000400), BFARVALID = bit 11 (0x00000800).

So 0x8200 → bits 9 and 15. Bit 15 = 0x00008000, which is UFSR bit 15-16 = ... UFSR bits [31:16], so bit 15 of CFSR is part of BFSR? No — BFSR is bits [15:8], so bit 15 is the top bit of BFSR, which is reserved/UN0? Actually BFSR: IBITERR(8), PRECISERR(9), IMPRECISERR(10), BFARVALID(11), bits 12-15 reserved (UN0).

Hmm, so bit 15 set would be reserved. That's odd. Let me reconsider: maybe the intended answer is BFARVALID = 0x00000800 and PRECISERR = 0x00000200, sum = 0x00000A00. But given is 0x00008200.

Hmm, maybe the question intends CFSR = 0x00008200 to be... Let's check: 0x8200 = 33280. Hmm, maybe the question author made an arithmetic slip, or maybe they intend: bit 15 (0x8000) ... Actually wait. Perhaps they intended BFARVALID in bit 15? Some people mistakenly think BFARVALID is bit 15? No.

Alternatively maybe they intended UFSR = 0x00008200? No, UFSR is upper halfword.

Let's reconsider: Maybe the author intended CFSR = 0x00000200 | 0x00008000... Hmm. Actually there's another thought: some might decode 0x8200 as: BFSR = 0x82 → BFARVALID (bit 3 of BFSR? no). If we take BFSR byte = 0x82 = bits 0 and 7 of that byte: bit 7 = BFARVALID? In the BFSR byte (bits 8-15), the bit positions within the byte: IBITERR is byte-bit 0, PRECISERR byte-bit 1, IMPRECISERR byte-bit 2, BFARVALID byte-bit 3. So 0x82 would be byte-bits 1 and 7 = PRECISERR and reserved bit 7 (CFSR bit 15). Hmm.

Alternatively maybe the author considered CFSR = 0x00008200 with UFSR = 0x0000, BFSR = 0x82... Hmm. Actually hold on — maybe they intended 0x00008200 as a typo for 0x00000A00? Let me think about which decode yields a coherent story: BFAR valid, precise bus error, at 0x20030000, which is beyond 192KB SRAM (192KB = 0x30000, so 0x20000000–0x2002FFFF is valid; 0x20030000 is just past the end). So the faulting access is a precise bus error (write, since PRECISERR for stores; for reads on some buses imprecise...). Actually PRECISERR means precise bus error: BFAR valid, and the instruction that caused it is the one that will be retried — the write (or instruction prefetch/read) that caused it. MMFAR is also 0x20030000 but MMFSR = 0 so MMFAR is not valid (and no MemManage fault). Actually the question says "say which address register is valid and what the faulting access was" — BFAR valid because BFARVALID=1; MMFAR contents are meaningless/stale (may be a leftover from a previous MemManage event or just coincidental — actually many parts don't implement MMFAR; the value equals BFAR likely because... hmm). Given the register dump shows both equal, we should note MMFAR is only meaningful when MMFSR indicates a MemManage fault (MMARVALID etc.), which it doesn't. So BFAR is the valid one.

So I should address the bit-15 issue honestly. Let me double check the ARM ARM CFSR bit assignments.

CFSR (0xE000ED28):
- Bits [7:0] MMFSR
  - bit 0: IACCVIOL
  - bit 1: DACCVIOL
  - bit 2: MMARVALID (actually MMARVALID is bit 7)
  - bit 3: MSTKERR
  - bit 4: MUNSTKERR
  - bit 5: reserved
  - bit 6: reserved (or STKERR...) hmm
  - Actually: MMARVALID = bit 7, MSTKERR = bit 8? No, that's BFSR territory.

Correct MMFSR (bits 7:0):
- bit 0 IACCVIOL
- bit 1 DACCVIOL
- bit 2 MMARVALID
- bit 3 MSTKERR
- bit 4 MUNSTKERR
- bit 7 MLSPERR

Hmm, actually MMARVALID is bit 7 of CFSR (0x80) per ARMv7-M: MMFSR: [0] IACCVIOL, [1] DACCVIOL, [2] MMARVALID, [3] MSTKERR, [4] MUNSTKERR, [7] MLSPERR. Yes that's right — bits 5,6 UNK.

BFSR (bits 15:8): [8] IBUSERR? Let's be careful. ARMv7-M BFSR: [8] IBUSERR (Instruction access flag error), [9] PRECISERR (Data access flag error), [10] IMPRECISERR, [11] BFARVALID. Yes.

UFSR (bits 31:16): [16] UNDEFINSTR, [17] INVSTATE, [18] INVPC, [19] NOCP, [24] UNALIGNED, [25] DIVBYZERO.

So CFSR = 0x00008200: bits 9 and 15. Bit 9 = PRECISERR. Bit 15 = UN0 (reserved, reads-as-zero on most implementations). Hmm, so if bit 15 is set, that's odd. Unless... hmm.

Hmm, could the author have intended a different mapping where they thought bit 15 = BFARVALID? Many people mistakenly recall BFARVALID as bit 15? Let's compute: If someone thinks BFSR occupies bits 15:8 and BFARVALID is the MSB... Some references (e.g., older CMSIS) define... Hmm. Actually! Wait. Maybe the author computed 0x8200 = 0x8000 + 0x0200 and thought bit 15 = BFARVALID mistakenly. Or perhaps they thought: BFARVALID = bit 16? No, then 0x10000.

Alternatively: Maybe they intended CFSR = 0x00000800 | 0x00000200 = 0x00000A00 but typed 0x8200. Or they intended UFSR = 0x8200 → hmm, UFSR bits: if 0x00008200 with UFSR halfword = 0x0000, no.

Hmm wait, another possibility: maybe the author intended the value in a different notation where CFSR bits: DIVBYZERO (bit 25)... no.

I think the honest, high-quality answer: decode strictly per ARMv7-M, note that bits 9 (PRECISERR) and 15 (which is UNK/reserved — or, if the intent was BFARVALID, note that BFARVALID is bit 11 = 0x800, so likely the intended value was 0x00000A00 or the writer meant bit 11/15 confusion). Hmm, but I want to be helpful and not pedantic. Let me handle it gracefully: Decode both readings.

Actually, hmm, let me reconsider whether bit 15 might be meaningful in some vendor CFSR? No, CFSR bits 12-15 are UNK/RES0 in ARMv7-M. Some vendors... no.

Given BFAR contains a plausible faulting address (0x20030000) and the story fits, I'll note: the dump as given has bit 15 set, which ARMv7-M reserves; almost certainly the intended flag was BFARVALID (bit 11). Either way, BFAR's validity: strictly, with the literal value, BFARVALID = 0, so BFAR would not be guaranteed valid; but the presence of a meaningful value and PRECISERR suggests BFARVALID was meant. I should mention it briefly and move on — flag the ambiguity but give the useful engineering answer.

Actually, I should be careful: the user asked to "name every status bit that is set and what it means." So I should enumerate. I'll present the strict decode and note the reserved bit, offering the likely intended decode.

Let me structure:

1. Register decode table.
   - HFSR = 0x40000000 → bit 30 VECTTBL? No. HFSR bits: [0] VECTTBL, [1] FORCED? Let's recall: HFSR (0xE000ED2C): bit 0 VECTTBL, bit 1 FORCED? Hmm. ARMv7-M HFSR: [30] FORCED, [1] VECTTBL, [25:24] DEBUGEVT, [9] DIVER? no.

   HFSR fields: bits [31:24]? Let me recall properly:
   - bit 30: FORCED (0x40000000)
   - bit 1: VECTTBL (0x00000002)
   - bit 25: DEBUGEVT (0x02000000)
   - bit 24: VECTKEY? no. Actually DEBUGEVT is bit 25 (0x02000000) in HFSR, and bit 24 is "Bit for vector table read error"? Hmm. Let me recall: HFSR: [31:25] RES0? Actually:
     - HFSR bit 30 = FORCED
     - HFSR bit 29? Hmm.
   
   ARMv7-M HFSR (Debug Fault Status Register):
   - [31:25] — Reserved (some parts: bit 24 = ? )
   - [30] FORCED
   - [25] DEBUGEVT
   - [24:2]? 
   - [1] VECTTBL
   
   Actually I'm fairly confident: FORCED = bit 30, VECTTBL = bit 1, DEBUGEVT = bit 25 (some devices have it). Also HFSR bit 24 "Bit 24 is reserved". Some cores (ARMv8-M) add other bits. Anyway, 0x40000000 = bit 30 = FORCED. Good, that's the key one: a configurable fault escalated to HardFault (because the corresponding handler wasn't enabled — MEMFAULTACT/BUSFAULTACT etc. not enabled, so it went to HardFault).

   - CFSR = 0x00008200: MMFSR = 0x00 (no MemManage), UFSR = 0x0000 (no UsageFault), BFSR = 0x82: PRECISERR (bit 9) set; bit 15 is reserved/UNK → likely meant BFARVALID.

2. Address register validity: BFAR is the meaningful one; MMFAR is not meaningful (MMFSR.MMARVALID not set — and BFARVALID bit ambiguity). Also note MMFAR only valid when MMFSR.MMARVALID = 1.

3. Faulting access: precise bus error on a data access — the processor knows exactly which access. With PRECISERR, BFAR is the exact address; the fault is synchronous so you can find the offending instruction from stacked PC. Typically a store (writes to a non-existent/unimplemented region produce precise bus faults; reads can be precise too if the bus responds with error, but for a nonexistent SRAM region on many parts, the write triggers it because write responses are checked; reads may return garbage or error). Actually on many Cortex-M parts, accessing beyond SRAM ends up on the code bus/interconnect default slave which returns an error response → precise error. Whether read or write, PRECISERR means the fault is taken synchronously (exception entry PC points at the faulting instruction, can be single-stepped/retried).

4. Most likely cause: 192 KB SRAM = 0x30000 bytes → valid range 0x20000000–0x2002FFFF. 0x20030000 is the first byte past the end. So out-of-bounds array/buffer overrun by a few bytes (index off-by-one, buffer sized 0x30000 or index reaching 0x30000), a linker script/heap-stack collision, or a pointer to a region defined in an old startup/linker script (e.g., part change from a 256KB/512KB part to 192KB), or memcpy/memset length overrun, DMA? No, DMA wouldn't be precise (DMA doesn't cause a core precise fault; it'd be a bus fault possibly imprecise). Also possible: an uninitialized pointer set to 0x20030000, or stack overflow of the main stack growing up into that region... Actually more precisely: a stack/heap overflow would fault on the first byte past the region.

Also mention: MMFAR being equal is a red herring/stale — no MMFAR meaning here; and CFSR is write-1-to-clear so check before clearing.

Also mention practical debugging: get stacked PC/LR from the exception frame, look at the instruction, use DWT/comp region hits, enable MemManage for early detection, put an MPU region for a guard page, check the linker's _estack/heap, check __Stack_Size, static analysis, watchpoint on 0x20030000 in a debugger, run with MPU background region.

Also note: since HFSR.FORCED set, the original fault was a BusFault (configurable fault) escalated because BusFault handler wasn't enabled (SHCSR.BUSFAULTENA=0) — common default in startup code. So enabling BUSFAULTENA + MEMFAULTENA + USAGEFAULTENA + DIV_0_TRP gives you the precise CFSR/BFAR on a separate handler instead of a generic HardFault.

Also worth noting: BFARVALID=0 (literal reading) would mean BFAR is UNPREDICTABLE; but the value 0x20030000 suspiciously matches the "just past 192 KB" boundary so treat as the faulting address. Actually if I want to be careful: I should mention that if BFARVALID truly is 0, then BFAR is not valid and you shouldn't trust 0x20030000 — but it's worth noting the coincidence. Hmm. I'll present it as: given PRECISERR is set, and the value is exactly the first address past 192 KB, this is the faulting address; the bit-15 in the dump is either a typo for BFARVALID (bit 11, 0x800) or a reserved-bit read as set on that part.

Also mention the alternative: some would decode 0x8200 as... no other coherent story. Let me also mention what UFSR=0 means: not UNALIGNED/DIVBYZERO/INVSTATE etc.

Also note: on a part with 192KB SRAM, sometimes there's CCM SRAM (STM32F4 has 128KB SRAM1 + 16KB CCM at 0x10000000, total 192KB? Actually STM32F407 has 112+16 = 128KB; STM32F446 has 128KB; STM32F303 has 96KB; 192KB parts: STM32F401? no (96KB). STM32L4? STM32F411 = 128KB. 192 KB: STM32F446? no. Hmm, 192KB = STM32F3? STM32G4? STM32H742? Let me think: 192KB SRAM parts: STM32F417? no 128. STM32F427? 192KB+64KB CCM = 256KB total, with SRAM1 at 0x20020000? Hmm. Actually STM32F429 has 192KB SRAM (SRAM1 112KB at 0x20000000, SRAM2 16KB at 0x2001C000? ...). Let me recall STM32F405/407: 128KB SRAM = 112KB SRAM1 at 0x20000000 + 16KB SRAM2 at 0x2001C000. Total 128. 192KB: STM32F427/437/429/439 have 192KB SRAM: SRAM1 16KB at 0x10000000 (CCM), SRAM2? Hmm: STM32F429: 192KB SRAM = SRAM1 (112KB @0x20000000) + SRAM2 (16KB @0x2001C000) + SRAM3 (64KB @0x20020000). So valid range 0x20000000-0x2002FFFF with a gap? SRAM1 0x20000000–0x2001BFFF (112KB), SRAM2 0x2001C000–0x2001FFFF (16KB), SRAM3 0x20020000–0x2002FFFF (64KB). Total = 192KB, ending exactly at 0x20030000. Nice — so 0x20030000 is the first byte past the end of SRAM on a 192KB part like STM32F429/439. Also STM32F446 has 128KB. Anyway, the point stands: it's exactly the end of RAM.

Also mention the "off-by-one at the top of RAM" pattern: buffer of exactly 192KB, or a pointer incremented to the end, or heap collision, or linker script says RAM ends at 0x20030000 (copied from a bigger part / different density).

Also possibly: DMA writing? No, DMA doesn't cause core bus fault. But: writing to a region that's mapped to nothing (e.g., a #define'd bogus address, or a struct pointer that got corrupted).

Also possible: stack overflow — main stack pointer initialized at end of RAM. If _estack was set to 0x20030000 (correct: full-down stack starts at end address; the topmost byte pushed is 0x2002FFFC). If someone set the vector table's initial SP to 0x20030000, that's fine (first push goes to 0x2002FFFF8). But if the linker's RAM length is 0x30000 and heap+stack overflow upward... Actually if heap grows up into the region and collides, first access at 0x20030000 would be a write → precise bus error. That's a classic.

Another cause: a "static" array declared with size from a #define RAM_SIZE = 0x30000 while the part has less... eh.

Also: accessing a peripheral address typo? No, the address is in SRAM space.

Also: uninitialized function pointer / corrupted pointer to 0x20030000 (exactly the boundary suggests size-derived pointer, not random corruption).

Let me also mention how to confirm: read stacked PC (from the exception stack frame) and disassemble; check if the instruction is a store (STR/LDR) — for PRECISERR on a store, the store is retried. Set an MPU region covering 0x20030000 as... actually MPU can't guard beyond RAM (MPU regions must be within memory? Actually MPU can cover it but region would be device/strongly-ordered... it can fault with MemManage instead). Better: enable MEMFAULT and add MPU region with no access to guard, or use DWT comparator watchpoint on the address. Also compile with -fstack-usage, check .map for heap/stack extents, enable heap allocation poisoning (configCHECK_FOR_STACK_OVERFLOW in FreeRTOS, malloc fails).

Also note: check whether it's actually a read of uninitialized/never-present region... Also consider "the code is fetching from that address" — but PRECISERR from an instruction prefetch would show as IMPRECISERR? No: instruction prefetch bus error → IBUSERR (bit 8) if precise... Actually IBUSERR: "Indicates a bus error occurred during an instruction access. ... If BFARVALID is set, the address is in BFAR"? Hmm, ARM: IBUSERR — "Instruction access flag error. Indicates a bus error occurred during an instruction access. If BFARVALID is set, the value returned for BFAR is the faulting address." And PRECISERR — "Precise data bus error. Indicates a precise data bus error occurred. If BFARVALID is set, BFAR contains the address of the instruction that caused the error." So PRECISERR = data access. Good, so it's a data read/write (not instruction fetch, which would be IBUSERR).

Note: For a store to a non-existent address, the fault is precise (write buffer? Actually for Cortex-M, stores to strongly-ordered/device... hmm). Anyway, PRECISERR strongly suggests a data access (load or store) and, per ARM, the fault is taken before any subsequent instructions execute, so the stacked PC identifies the instruction.

Note: For reads of a region that doesn't exist, some interconnects give an error response → precise; others give a default response with no error → no fault, just garbage. The fact we got a precise bus error means the interconnect returned an ERROR response for that address — consistent with a hole in the memory map (bus default slave / decode error).

Also, MMFAR == BFAR: On many implementations, MMFAR and BFAR are separate registers; the MMFAR value here is either stale from a previous event or the vendor ties them. Since MMFSR = 0 (no MemManage fault), MMFAR is not valid; don't chase it.

Let me now write the answer, well-structured with a decode table, then validity, then cause, then next steps. Keep it reasonably tight but complete. Use headers and tables. Moderate length.

I should also mention: HFSR.FORCED = the reason you're in HardFault rather than BusFault; and the "escalation" chain. Also mention that CFSR is W1C and you should capture it.

Also note the reserved bit issue in a short "sanity note" so the user can double check their dump/typo.

Let me write it.

One more detail: "which address register is valid" — BFAR (because BFARVALID set... under the intended reading). And state that MMFAR is meaningless here.

Also I could give the arithmetic: 192 KB = 192 × 1024 = 196,608 = 0x30000 → RAM spans 0x20000000..0x2002FFFF; fault address = RAM_end exactly. Off-by-one/end-of-buffer.

Write it now.
</thinking>

## 1. Bit‑by‑bit decode

**HFSR = 0x40000000 (Debug Fault Status Register, 0xE000ED2C)**

| Bit | Field | Value | Meaning |
|---|---|---|---|
| 30 | `FORCED` | 1 | The HardFault was **not** caused directly by the core. A *configurable* fault (MemManage, BusFault or UsageFault) was taken and **escalated** to HardFault because its own handler wasn't enabled (`SHCSR.MEMFAULTENA / BUSFAULTENA / USAGEFAULTENA = 0`, the reset default on most startup code). So: ignore `HardFault_Handler` as "the fault" — it's just the escalation sink; the real fault is described in CFSR. |
| 1 | `VECTTBL` | 0 | Not a vector‑table read error. |
| 25 | `DEBUGEVT` | 0 | Not an external debug event. |

**CFSR = 0x00008200 (Configurable Fault Status Register, 0xE000ED28)**

Split it into its three views: `MMFSR = CFSR[7:0]`, `BFSR = CFSR[15:8]`, `UFSR = CFSR[31:16]`.

| Slice | Value | Verdict |
|---|---|---|
| `MMFSR` (0xE000ED28[7:0]) | `0x00` | No MemManage fault at all: `IACCVIOL`(b0), `DACCVIOL`(b1), `MMARVALID`(b7), `MSTKERR`(b3), `MUNSTKERR`(b4), `MLSPERR`(b7) all clear. **The MPU is not involved.** |
| `UFSR` (…[31:16]) | `0x0000` | No UsageFault: not `UNDEFINSTR`(b16), `INVSTATE`(b17, e.g. bad branch to Thumb‑0), `INVPC`(b18), `NOCP`(b19), `UNALIGNED`(b24), `DIVBYZERO`(b25). |
| `BFSR` (…[15:8]) | `0x82` | **bit 9 `PRECISERR` = 1** → *Precise data bus error*. `IBUSERR`(b8, instruction‑access bus error) = 0, `IMPRECISERR`(b10) = 0, `BFARVALID`(b11) = 0 in the literal value. |

> **Sanity note on your dump:** as written, only `PRECISERR` is legitimately set; **CFSR bits 12–15 are RES0/UNK** in ARMv7‑M, so bit 15 (`0x8000`) shouldn't read as 1. The dump is almost certainly meant to be `0x00000A00` = `BFARVALID` (bit 11, `0x800`) + `PRECISERR` (bit 9, `0x200`) — i.e. a bit‑number slip. The rest of the story only makes sense with `BFARVALID` set, and the address in BFAR is exactly the boundary value (see §3), so I'll treat **BFARVALID = 1** as the intent. Worth re‑reading the register (CFSR is **write‑1‑to‑clear**, so capture it once and don't clear it twice) or fixing the typo before you act on it.

## 2. Which address register is valid, and what the access was

* **BFAR (0xE000ED36) is the valid one** — `BFARVALID = 1` (under the intended decode) means BFAR holds the **exact** address of the offending access. Value: **`0x20030000`**.
* **MMFAR is *not* meaningful here.** MMFAR is only architecturally valid when `MMFSR.MMARVALID = 1`, which it isn't. Its contents are stale/residual (or, on some implementations, an alias/previous value). Its coincidence with BFAR is a red herring — **do not chase an MPU explanation**; `MMFSR = 0x00` proves the MMU/MPU generated nothing.
* **Nature of the fault:** `PRECISERR` = a **data** access (load or store, *not* an instruction prefetch — that would set `IBUSERR`), and it is **precise**: the core knows exactly which instruction and which address, the fault is taken synchronously, and the faulting access is the next thing to be retried. Consequence: the **stacked PC** (the return address on the exception frame) points **directly at the faulting load/store** — you don't need the imprecise‑error "search for the culprit later" approach. A precise bus error means the bus/interconnect returned an **ERROR response** (a decode error from a default/idle slave), i.e. the address is not backed by anything, rather than "returned garbage silently".

## 3. Most likely cause

Do the arithmetic: **192 KB = 192 × 1024 = 196 608 = 0x30000.** So SRAM occupies **`0x20000000` – `0x2002FFFF`**, and the faulting address **`0x20030000` is exactly the first byte past the top of RAM** (this is the layout of, e.g., STM32F427/429/439, where SRAM1+SRAM2+SRAM3 sum to 192 KB and end at 0x2002FFFF).

That "one byte past the end of RAM" signature points overwhelmingly to a **buffer overrun / out‑of‑bounds write or read into non‑existent SRAM**:

* **Array/buffer overrun of one element** — `buf[N]` written at index `N` (off‑by‑one loop bound `<=` vs `<`), `memcpy`/`strcpy`/`snprintf` writing `N+1` bytes, a FIFO/ring buffer whose tail index reaches the end without wrapping.
* **Heap ↔ stack collision** — the linker's RAM block is 0x30000; if the heap (malloc/new) grows up into the top‑of‑RAM stack region (or the other way), the first `malloc`/push that crosses 0x2002FFFF faults here. Very common with a big static array plus FreeRTOS heap.
* **Linker script / device‑header mismatch** — `RAM` length or `__Stack_Size`/`_estack` copied from a bigger or different‑density part (e.g. a 256 KB or 512 KB device in the same family), or a `#define RAM_SIZE 0x30000` used to size a scratch buffer that no longer fits. On a part you may have down‑selected in the project without updating the scatter file.
* **Stack overflow of the main (MSP) stack** — the interrupt stack runs down from `_estack`; if the image is laid out so the stack/heap meets, an over‑deep call chain or a big local array (`uint8_t tmp[4096];`) blows through the end of RAM.
* **A pointer derived from a RAM‑end symbol** (e.g. `end_of_pool`, `sHeapEnd`, `&__HeapLimit`) used as a write target, or a `0x20030000` value from an uninitialised/computed pointer. Because the address is *exactly* the boundary, this is size arithmetic, not random bit corruption (random corruption would give you a scattered address, not a perfect off‑by‑one).

Less likely, but keep in mind: a **write to an address that aliases into a hole in the memory map** due to a bad pointer/stride calculation, or a **write‑only‑to‑nothing region** used as a DMA descriptor ring in the wrong SRAM block.

## 4. How to nail it in five minutes

1. **Use the stacked frame.** From `HardFault_Handler`, pull the exception frame (`MSP`/`PSP` per `EXC_RETURN` bit 2) → **stacked R0–R3, R12, LR, PC**. The stacked **PC is the faulting instruction** (precise!). Disassemble it: if it's an `STR`/`LDM`/`memcpy` inlined store, look at the base register + index in R0/R1 — you'll see the overrun directly.
2. **Get out of the HardFault sink.** In your fault handler / at startup set `SHCSR |= MEMFAULTENA | BUSFAULTENA | USAGEFAULTENA` (and `SCB->SHCSR |= SCB_SHCSR_USGFAULTENA`), plus `CCR`/`SCB->SHCSR` `DIV_0_TRP`, `UNALIGNEDTRP` if you want. Then a BusFault lands in `BusFault_Handler` with CFSR/BFAR intact and a much shorter call stack. Save CFSR/HFSR/BFAR/MMFAR/stacked registers to a `.noinit`/backup‑RAM struct and read them after a watchdog reset if the fault is unrecoverable.
3. **Check the map file.** Confirm the `RAM` origin/length in the linker script or scatter file, the sum of `.bss + .data + heap + stack` vs 0x30000, and that `__Stack_Init/_estack`/`__HeapBase/__HeapLimit` match the actual part. Compare against the device datasheet's real SRAM layout (and note whether you have multiple SRAM blocks / a CCM block at `0x10000000` that is **not** accessible from DMA or from some low‑power modes — a separate classic bug).
4. **Catch it earlier and closer to the culprit.** Put a **DWT watchpoint (write) on `0x20030000`** or on the last valid word `0x2002FFFC`, or an MPU region with a no‑access guard band around the top of RAM so you get a `DACCVIOL` at the *last in‑bounds* access instead of an escalated bus fault. Enable `configCHECK_FOR_STACK_OVERFLOW` / `configRECORD_STACK_HIGH_ADDRESS` (FreeRTOS), `malloc` failure hooks, `-fstack-usage`, and a compile‑time `_Static_assert` that your big buffers fit.

**One‑line summary:** `HFSR.FORCED` = a BusFault was escalated to HardFault; `CFSR.BFSR.PRECISERR` = a **precise data‑access bus error** (with `BFARVALID` intended), `MMFSR`/`UFSR` clean, so **BFAR = 0x20030000 is the valid faulting address** (MMFAR is stale/meaningless); and 0x20030000 is precisely the first byte **above** the 192 KB SRAM window at 0x20000000–0x2002FFFF — i.e. an off‑by‑one/buffer overrun or heap‑stack overrun past the end of RAM.