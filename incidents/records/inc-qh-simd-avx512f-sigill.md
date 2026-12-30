---
id: inc-qh-simd-avx512f-sigill
date: 2026-12-27
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-qh-simd-avx512f-sigill

**Detection.** 21 qh_matching SIGILL coredumps in one minute; kernel traps: invalid opcode in qh-matching, triggered by the simd_avx2_probe_target test child

**Derived rule.** SIMD kernels using 256-bit qword intrinsics (_mm256_max_epi64 family) are AVX-512F, not AVX2: gate on avx512f too, declare it in target_feature, and set target-cpu=x86-64-v3 instead of native on distcc-shared repos (native inherits builder AVX-512).

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/QuestHive/QuestHive/crates/qh-matching/src/simd.rs:96`
- `/home/wyatt/dev/src/github.com/WyattAu/QuestHive/QuestHive/.cargo/config.toml:12`
