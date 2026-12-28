/* UMF-8S-SI B01 — ABI declarations: PRP1 (80 B), WNT1 (96 B), RCP1 (96 B).
 * C11, packed little-endian wire layouts. Mirrored byte-for-byte by abi/abi.py.
 * Status: header written and layout-checked in Python; C11 compilation NOT verified
 * (no C compiler available in the execution environment) -> Phase 5 item OPEN.
 */
#ifndef UMF_ABI_H
#define UMF_ABI_H

#include <stdint.h>
#include <stddef.h>

#pragma pack(push, 1)

/* PRP1 — PNRG1 program header / descriptor, 80 bytes. */
typedef struct {
    char     magic[4];        /* "PRP1" */
    uint16_t version;         /* 1 */
    uint16_t flags;           /* bit0: static-typed (compiler51), bit1: dyadic-Q31 */
    uint16_t n_states;        /* 1..128 */
    uint16_t n_inputs;        /* 1..128 */
    uint16_t n_outputs;       /* 1..128 */
    uint16_t epoch_K;         /* MF31-RP epoch length selected */
    uint32_t tick_limit;      /* <= 8192 per packet */
    uint32_t code_len;        /* PNRG1 bytecode length <= 4096 */
    uint8_t  stack_max;       /* 16 */
    uint8_t  roles_max;       /* 16 */
    uint8_t  scratch_max;     /* 32 */
    uint8_t  rep_max;         /* 32 */
    uint8_t  reserved[20];    /* zero */
    uint8_t  program_sha256[32];
} umf_prp1_t;

/* WNT1 — signed warrant, 96 bytes. qg_bits: bit0=QG1..bit3=QG4. */
typedef struct {
    char     magic[4];        /* "WNT1" */
    uint16_t version;         /* 1 */
    uint16_t qg_bits;         /* set bits are the ONLY gates claimed passed */
    uint16_t flags;           /* bit0: cross_os_verified */
    uint64_t issued_epoch;
    uint16_t n_states;
    uint16_t n_inputs;
    uint16_t n_outputs;
    uint16_t reserved0;
    uint8_t  law_sha256[32];
    uint8_t  witness_sha256[32];
    uint8_t  reserved1[6];
} umf_wnt1_t;

/* RCP1 — rolling checkpoint receipt, 96 bytes.
 * Full Ed25519 signature (64 B) is stored in the QJournal record; the receipt
 * carries the first 18 bytes of the signature as a binding tag.
 */
typedef struct {
    char     magic[4];        /* "RCP1" */
    uint8_t  version;         /* 1 */
    uint8_t  projection;      /* 0=Pi_2b0, 1=Pi_CF, 2=Pi_I */
    uint32_t epoch;           /* epoch index */
    uint16_t epoch_K;
    uint16_t state_dim;
    uint8_t  state_sha256[32];
    uint8_t  chain_sha256[32];
    uint8_t  sig_tag[18];
} umf_rcp1_t;

#pragma pack(pop)

_Static_assert(sizeof(umf_prp1_t) == 80, "PRP1 must be 80 bytes");
_Static_assert(sizeof(umf_wnt1_t) == 96, "WNT1 must be 96 bytes");
_Static_assert(sizeof(umf_rcp1_t) == 96, "RCP1 must be 96 bytes");

#endif /* UMF_ABI_H */
